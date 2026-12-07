"""
Serveur API local (loopback) de Hermes Local.

Expose les outils locaux sur HTTP pour une interface externe (Hermes/NOUS,
UI web locale) SANS jamais ouvrir la machine :

Garde-fous de sécurité (obligatoires) :
    1. bind 127.0.0.1 UNIQUEMENT — le serveur refuse de démarrer sinon
       (aucun 0.0.0.0, aucun tunnel, aucun relais)
    2. token obligatoire sur CHAQUE requête (Authorization: Bearer <token>),
       stocké dans Config.LOCAL_API_TOKEN_FILE (chmod 600, hors dépôt),
       comparaison en temps constant
    3. contrôle du header Host (127.0.0.1 / localhost uniquement) et refus
       de tout header Origin étranger → bloque CSRF et DNS rebinding
    4. aucun header CORS renvoyé
    5. endpoints d'écriture (taches done, skills write) désactivés tant que
       Config.LOCAL_API_ALLOW_WRITE est False
    6. limite de taille de body, rate limiting, logs sans contenu des prompts
    7. fichiers statiques du complément Office sur GET /addin/<nom> : aucun secret,
       servis SANS token Bearer (le volet Office charge l'URL du manifeste sans header)
       mais avec le même contrôle Host/Origin loopback ; toute donnée passe par
       /api/* qui exige le token

Lancement : python cli.py serve [--port 11435]

Compatibilité : Python 3.12+
"""

import hmac
import json
import logging
import secrets
import stat
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, Optional, Tuple
from urllib.parse import urlparse, parse_qs as _parse_qs

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

LOOPBACK_HOSTS = {"127.0.0.1", "localhost", "[::1]"}

UI_HTML = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<title>Hermes Local</title>
<style>
body{font-family:system-ui,sans-serif;max-width:760px;margin:2rem auto;padding:0 1rem;background:#111;color:#eee}
input,textarea{width:100%;box-sizing:border-box;background:#222;color:#eee;border:1px solid #444;border-radius:6px;padding:.5rem;margin:.2rem 0}
button{background:#3b82f6;color:#fff;border:0;border-radius:6px;padding:.5rem 1rem;cursor:pointer}
#out{background:#000;border:1px solid #333;border-radius:6px;padding:1rem;white-space:pre-wrap;margin-top:1rem;min-height:6rem}
label{font-size:.85rem;color:#aaa}
</style></head><body>
<h1>Hermes Local — UI loopback</h1>
<p><a style="color:#7ab3ff" href="/addin/hermes.html">Volet complément Office (Word/Excel/PowerPoint)</a></p>
<label>Token local (lu dans ~/.hermes_local/.api_token, jamais transmis ailleurs)</label>
<input id="token" type="password" placeholder="token">
<label>Message</label>
<textarea id="msg" rows="3" placeholder="Votre question..."></textarea>
<button onclick="ask()">Envoyer (chat)</button>
<button onclick="askKb()">Poser à la base (kb ask)</button>
<button onclick="searchAll()">Recherche globale</button>
<div id="out"></div>
<script>
const api = p => fetch(p, {method:'POST',
  headers:{'Authorization':'Bearer '+document.getElementById('token').value,'Content-Type':'application/json'},
  body: JSON.stringify(JSON.parse(document.getElementById('args').value || '{}'))});
function show(p){p.then(r=>r.json()).then(d=>{document.getElementById('out').textContent=JSON.stringify(d,null,2)})
  .catch(e=>{document.getElementById('out').textContent='Erreur: '+e})}
function ask(){show(api('/api/chat').then(()=>fetch('/api/chat',{method:'POST',headers:{'Authorization':'Bearer '+document.getElementById('token').value,'Content-Type':'application/json'},body:JSON.stringify({message:document.getElementById('msg').value})})))}
function askKb(){show(fetch('/api/kb/ask',{method:'POST',headers:{'Authorization':'Bearer '+document.getElementById('token').value,'Content-Type':'application/json'},body:JSON.stringify({question:document.getElementById('msg').value})}))}
function searchAll(){show(fetch('/api/search',{method:'POST',headers:{'Authorization':'Bearer '+document.getElementById('token').value,'Content-Type':'application/json'},body:JSON.stringify({query:document.getElementById('msg').value})}))}
</script></body></html>"""


def get_or_create_token(token_file: Optional[Path] = None) -> str:
    """Lit ou crée le token d'accès local (chmod 600, jamais affiché en clair dans les logs)."""
    path = Path(token_file or Config.LOCAL_API_TOKEN_FILE)
    if path.exists():
        return path.read_text(encoding="ascii").strip()
    token = secrets.token_urlsafe(32)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(token + "\n", encoding="ascii")
    path.chmod(stat.S_IRUSR | stat.S_IWUSR)
    return token


class _RateLimiter:
    """Rate limiting simple : N requêtes par fenêtre de 60 s."""

    def __init__(self, limit: int):
        self.limit = limit
        self._hits: list = []
        self._lock = threading.Lock()

    def allow(self) -> bool:
        now = time.monotonic()
        with self._lock:
            self._hits = [t for t in self._hits if now - t < 60]
            if len(self._hits) >= self.limit:
                return False
            self._hits.append(now)
            return True


class HermesRequestHandler(BaseHTTPRequestHandler):
    """Handler HTTP : auth token + Host + Origin, JSON uniquement."""

    server_version = "HermesLocal/1.0"
    token: str = ""
    allow_write: bool = False
    max_body: int = 1_048_576
    rate_limiter: Optional[_RateLimiter] = None

    def log_message(self, format, *args):  # noqa: A002 - signature stdlib
        logger.info("%s %s", self.command, self.path)  # jamais de body/prompt logué

    def _send_json(self, code: int, data: Any) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, code: int, html: str) -> None:
        body = html.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _auth_ok(self) -> bool:
        if self.rate_limiter is not None and not self.rate_limiter.allow():
            self._send_json(429, {"error": "rate limit dépassé"})
            return False
        auth = self.headers.get("Authorization", "")
        if not auth.startswith("Bearer "):
            self._send_json(401, {"error": "token manquant (Authorization: Bearer <token>)"})
            return False
        if not hmac.compare_digest(auth[len("Bearer "):].strip(), self.token):
            self._send_json(401, {"error": "token invalide"})
            return False
        return True

    def _check_host(self) -> bool:
        host = (self.headers.get("Host") or "").split(":")[0].strip("[]").lower()
        if host not in LOOPBACK_HOSTS:
            self._send_json(403, {"error": "Host non autorisé (loopback uniquement)"})
            return False
        origin = self.headers.get("Origin")
        if origin:
            parsed = urlparse(origin)
            if (parsed.hostname or "").lower() not in LOOPBACK_HOSTS:
                self._send_json(403, {"error": "Origin non autorisé"})
                return False
        return True

    def _read_body(self) -> Optional[Dict[str, Any]]:
        length = int(self.headers.get("Content-Length") or 0)
        if length > self.max_body:
            self.close_connection = True  # on ferme : le client ne peut plus envoyer le body
            self._send_json(413, {"error": "body trop volumineux"})
            return None
        if length == 0:
            return {}
        raw = self.rfile.read(length)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send_json(400, {"error": "JSON invalide"})
            return None
        if not isinstance(data, dict):
            self._send_json(400, {"error": "JSON objet attendu"})
            return None
        return data

    def _require_write(self, body: Optional[Dict[str, Any]] = None, action: str = "fichier/ecrire") -> bool:
        if not self.allow_write:
            self._send_json(403, {"error": "écriture désactivée (LOCAL_API_ALLOW_WRITE=False)"})
            return False
        # C3 : aucune action d'écriture sans confirmation humaine explicite (confirmed=true)
        from hermes_local.securite.autorisation import policy, AutorisationError
        try:
            policy.check(action, confirmed=bool((body or {}).get("confirmed", False)), source="api")
        except AutorisationError as e:
            self._send_json(403, {"error": str(e)})
            return False
        return True

    def _serve_addin(self, name: str) -> None:
        """Sert un fichier statique du complément Office (liste blanche, loopback)."""
        from hermes_local.interfaces.office_addin import ADDIN_FILES, safe_addin_path
        p = safe_addin_path(name)
        if p is None:
            self._send_json(404, {"error": "fichier addin inconnu"})
            return
        body = p.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", ADDIN_FILES[p.name])
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _dispatch(self, method: str) -> None:
        if not self._check_host():
            return
        path = urlparse(self.path).path.rstrip("/") or "/"

        # Complément Office : fichiers statiques sans secret, sans token Bearer
        # (le volet charge l'URL du manifeste sans header Authorization).
        if method == "GET" and path.startswith("/addin/"):
            if self.rate_limiter is not None and not self.rate_limiter.allow():
                self._send_json(429, {"error": "rate limit dépassé"})
                return
            self._serve_addin(path[len("/addin/"):])
            return
        if not self._auth_ok():
            return

        if method == "GET" and path == "/":
            self._send_html(200, UI_HTML)
            return
        if method == "GET" and path == "/api/status":
            from hermes_local.core.ia_local import ia_manager
            self._send_json(200, ia_manager.get_status())
            return
        if method == "GET" and path == "/api/skills":
            from hermes_local.espaces.skills import list_skills
            from hermes_local.espaces.registry import selectionner_skills
            qs = _parse_qs(urlparse(self.path).query)
            requete = qs.get("requete", [""])[0]
            try:
                conf_max = int(qs.get("confiance_min", ["4"])[0])
            except ValueError:
                conf_max = None
            if conf_max is not None and not 1 <= conf_max <= 4:
                conf_max = None
            if conf_max is None:
                self._send_json(400, {"erreur": "confiance_min invalide (entier 1..4 attendu)"})
                return
            if requete or "confiance_min" in qs:
                # routage LLM en deux temps : pré-filtrage déterministe (0 token)
                self._send_json(200, selectionner_skills(requete, conf_max))
            else:
                self._send_json(200, {"skills": list_skills(inclure_write=self.allow_write)})
            return
        if method == "GET" and path == "/api/taches":
            from hermes_local.espaces.taches import TaskManager
            self._send_json(200, {"taches": [t.to_dict() for t in TaskManager().list()]})
            return
        if method == "GET" and path == "/api/dashboard":
            from hermes_local.espaces.dashboard import metrics
            self._send_json(200, metrics())
            return

        if method == "POST":
            body = self._read_body()
            if body is None:
                return
            if path == "/metrics":
                from hermes_local.systeme.doctor import run_doctor
                from hermes_local.core.ia_local import api_calls_stats
                d = run_doctor()
                stats = api_calls_stats(jours=1)
                lignes = [
                    "# HELP hermes_doctor_ok 1 si tous les diagnostics passent",
                    "# TYPE hermes_doctor_ok gauge",
                    f"hermes_doctor_ok {1 if d['ok'] else 0}",
                    "# HELP hermes_api_calls_jour Appels API externes aujourd'hui",
                    "# TYPE hermes_api_calls_jour gauge",
                    f"hermes_api_calls_jour {stats['total']}",
                ]
                body = ("\n".join(lignes) + "\n").encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/plain; version=0.0.4")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if path == "/api/chat":
                self._handle_chat(body)
                return
            if path == "/api/translate":
                from hermes_local.core.ia_local import ia_manager
                lang = body.get("lang", "en-fr")
                try:
                    from_lang, to_lang = lang.split("-")
                except ValueError:
                    self._send_json(400, {"error": "lang au format 'xx-yy'"})
                    return
                traduction, sources = ia_manager.translate_document(body.get("text", ""), from_lang, to_lang)
                self._send_json(200, {"traduction": traduction, "source": ",".join(sources) if sources else "unavailable"})
                return
            if path == "/api/kb/ask":
                from hermes_local.knowledge.knowledge_base import KnowledgeBase
                reponse, source = KnowledgeBase().ask(body.get("question", ""), top_k=int(body.get("top_k", 3)))
                from hermes_local.securite.privacy import redact_sensitive
                self._send_json(200, {"reponse": redact_sensitive(reponse), "source": source})
                return
            if path == "/api/kb/search":
                from hermes_local.knowledge.knowledge_base import KnowledgeBase
                results = KnowledgeBase().search(body.get("query", ""), top_k=int(body.get("top_k", 5)))
                self._send_json(200, {"results": results})
                return
            if path == "/api/search":
                from hermes_local.knowledge.recherche import search_all
                self._send_json(200, {"results": search_all(body.get("query", ""),
                                                             top_k=int(body.get("top_k", 10)))})
                return
            if path == "/api/memoire/recall":
                from hermes_local.espaces.memoire import MemoireManager
                self._send_json(200, {"memoires": MemoireManager().recall(
                    body.get("query", ""), top_k=int(body.get("top_k", 5)))})
                return
            if path == "/api/relecture":
                from hermes_local.knowledge.relecture import relire
                corrige, source = relire(body.get("text", ""), niveau=body.get("niveau", "correct"))
                self._send_json(200, {"corrige": corrige, "source": source})
                return
            if path == "/api/office/assist":
                from hermes_local.interfaces.office_addin import assist
                try:
                    reponse, source = assist(
                        body.get("consigne", ""), selection=body.get("selection", ""),
                        historique=body.get("historique") or None,
                        model=body.get("model"),
                        temperature=float(body.get("temperature", 0.4)))
                except ValueError as e:
                    self._send_json(400, {"error": str(e)})
                    return
                if reponse is None:
                    self._send_json(503, {"error": "aucun service disponible"})
                    return
                from hermes_local.securite.privacy import redact_sensitive
                self._send_json(200, {"reponse": redact_sensitive(reponse), "source": source})
                return
            if path == "/api/taches/done":
                if not self._require_write(body, action="taches/done"):
                    return
                from hermes_local.espaces.taches import TaskManager
                t = TaskManager().complete(body.get("id", ""))
                self._send_json(200 if t else 404, {"ok": bool(t)})
                return
            if path == "/api/skills/run":
                if self.allow_write:
                    # C3 : confirmation humaine explicite requise pour tout skill en mode ecriture
                    if not self._require_write(body, action="skills/run"):
                        return
                else:
                    body = dict(body)
                from hermes_local.espaces.skills import run_skill, SkillsError
                try:
                    res = run_skill(body.get("skill", ""), body.get("params") or {},
                                    allow_write=self.allow_write)
                except SkillsError as e:
                    self._send_json(400, {"error": str(e)})
                    return
                self._send_json(200, res)
                return
            self._send_json(404, {"error": f"route inconnue : {method} {path}"})
            return

        self._send_json(404, {"error": f"route inconnue : {method} {path}"})

    def _handle_chat(self, body: Dict[str, Any]) -> None:
        from hermes_local.core.ia_local import ia_manager
        from hermes_local.espaces.memoire import MemoireManager
        from hermes_local.systeme.observabilite import log_event
        trace_id = log_event(commande="api/chat", espace=body.get("espace", "pro"),
                             taille_contexte=len(str(body.get("message", ""))))
        from hermes_local.espaces.sessions import SessionManager, SessionError

        messages = body.get("messages")
        session_id = body.get("session")
        if session_id:
            try:
                messages = SessionManager().messages(session_id, roles=["system", "user", "assistant"])
            except SessionError:
                messages = []
        if not messages:
            messages = []
            if body.get("system"):
                messages.append({"role": "system", "content": body["system"]})
            messages.append({"role": "user", "content": body.get("message", "")})
        else:
            messages = list(messages) + [{"role": "user", "content": body.get("message", "")}]

        if body.get("memoire"):
            ctx = MemoireManager().context_for(body.get("message", ""))
            if ctx:
                messages.insert(0, {"role": "system", "content": ctx})

        response, source = ia_manager.chat(
            messages, model=body.get("model"), temperature=float(body.get("temperature", 0.7))
        )
        if response is None:
            self._send_json(503, {"error": "aucun service disponible"})
            return
        if session_id:
            try:
                SessionManager().append(session_id, "user", body.get("message", ""))
                SessionManager().append(session_id, "assistant", response)
            except SessionError:
                pass
        self._send_json(200, {"response": response, "source": source, "session": session_id})

    def do_GET(self):
        self._dispatch("GET")

    def do_POST(self):
        self._dispatch("POST")


def create_server(host: Optional[str] = None, port: Optional[int] = None,
                  token: Optional[str] = None,
                  allow_write: Optional[bool] = None) -> ThreadingHTTPServer:
    """
    Crée le serveur HTTP. Refuse tout bind non-loopback.
    En test : port=0 (port éphémère), host forcé 127.0.0.1.
    """
    host = host if host is not None else Config.LOCAL_API_HOST
    if host not in ("127.0.0.1", "localhost"):
        raise ValueError(f"Bind interdit sur {host!r} : loopback 127.0.0.1 uniquement")
    bind_host = "127.0.0.1" if host == "localhost" else host
    port = Config.LOCAL_API_PORT if port is None else port
    token = token if token is not None else get_or_create_token()
    allow_write = Config.LOCAL_API_ALLOW_WRITE if allow_write is None else allow_write

    handler = type("BoundHandler", (HermesRequestHandler,), {
        "token": token,
        "allow_write": allow_write,
        "max_body": Config.LOCAL_API_MAX_BODY,
        "rate_limiter": _RateLimiter(Config.LOCAL_API_RATE_LIMIT),
    })
    server = ThreadingHTTPServer((bind_host, port), handler)
    server.daemon_threads = True
    return server


def run_server(host: Optional[str] = None, port: Optional[int] = None) -> None:
    """Démarre le serveur (bloquant)."""
    if not Config.LOCAL_API_ENABLED:
        raise RuntimeError("API locale désactivée (Config.LOCAL_API_ENABLED=False)")
    server = create_server(host=host, port=port)
    actual_host, actual_port = server.server_address[:2]
    print(f"Hermes Local API : http://{actual_host}:{actual_port} (loopback uniquement)")
    print(f"Token requis   : {Config.LOCAL_API_TOKEN_FILE} (chmod 600)")
    print(f"Écriture       : {'activée' if Config.LOCAL_API_ALLOW_WRITE else 'DÉSACTIVÉE'}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
