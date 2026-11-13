"""
Veille locale : sujets de veille internet + flux RSS + signets résumés (espace privé).

    - sujets de veille définis à l'utilisation (Config.VEILLE_SUJJETS_FILE) :
      littérature (arXiv + Crossref), actualités (recherche web + flux RSS du sujet),
      documents téléchargeables (recherche web filetype:pdf + téléchargement local)
    - flux RSS/Atom parsés en stdlib (xml.etree), sans dépendance
    - signets stockés en JSON (Config.VEILLE_FILE) avec résumé IA local
      de la page (via web.fetch_url)
    - ingest_kb() pousse les signets dans la base de connaissances
      (collection 'hermes_veille') pour les retrouver en RAG

Le réseau n'est utilisé que si l'utilisateur appelle explicitement
fetch_flux / ajouter_signet / executer_sujet / chercher (jamais en arrière-plan).

Compatibilité : Python 3.12+
"""

import json
import logging
import re
import uuid
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import quote_plus, unquote, urlparse

from config import Config
from ia_local import ia_manager

logger = logging.getLogger(__name__)

DEFAULT_FILE = Config.VEILLE_FILE
DEFAULT_SUJJETS_FILE = getattr(Config, "VEILLE_SUJJETS_FILE", Config.VEILLE_DIR / "sujets.json")
DEFAULT_DOWNLOADS_DIR = getattr(Config, "VEILLE_DOWNLOADS_DIR", Config.VEILLE_DIR / "telechargements")
VEILLE_COLLECTION = "hermes_veille"
TYPES_VEILLE = ("litterature", "actus", "documents")
DEFAULT_MAX_PAR_TYPE = 5
DEFAULT_MAX_DOWNLOAD_BYTES = 20_000_000
VEILLE_USER_AGENT = "HermesLocal/1.0 (veille)"


def _nettoyer_html(html: str) -> str:
    return re.sub(r"<[^>]+>", " ", html or "")


def fetch_flux(url: str, max_items: int = 10) -> List[Dict[str, str]]:
    """Récupère et parse un flux RSS/Atom. Retourne [{titre, lien, date, resume}].

    Garde-fou : en mode local-only (HERMES_LOCAL_ONLY=1), refuse tout appel réseau.
    """
    if Config.LOCAL_ONLY:
        raise ValueError("mode local-only (HERMES_LOCAL_ONLY=1) : aucun appel réseau autorisé")
    import requests
    r = requests.get(url, timeout=20, headers={"User-Agent": "HermesLocal/1.0"})
    r.raise_for_status()
    root = ET.fromstring(r.content)
    items: List[Dict[str, str]] = []
    for item in root.iter("item"):
        items.append({
            "titre": (item.findtext("title") or "").strip(),
            "lien": (item.findtext("link") or "").strip(),
            "date": (item.findtext("pubDate") or item.findtext("published") or "").strip(),
            "resume": _nettoyer_html(item.findtext("description") or "")[:500].strip()
        })
        if len(items) >= max_items:
            break
    if not items:  # Atom
        ns = {"a": "http://www.w3.org/2005/Atom"}
        for entry in root.findall("a:entry", ns):
            lien = ""
            for link in entry.findall("a:link", ns):
                if link.get("href"):
                    lien = link.get("href")
                    break
            items.append({
                "titre": (entry.findtext("a:title", "", ns)).strip(),
                "lien": lien,
                "date": (entry.findtext("a:published", "", ns) or entry.findtext("a:updated", "", ns)).strip(),
                "resume": _nettoyer_html(entry.findtext("a:summary", "", ns))[:500].strip()
            })
            if len(items) >= max_items:
                break
    return items


def _guard_reseau() -> None:
    if Config.LOCAL_ONLY:
        raise ValueError("mode local-only (HERMES_LOCAL_ONLY=1) : aucun appel réseau autorisé")


def _slug(texte: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (texte or "").lower()).strip("-")
    return slug[:60] or "sujet"


def _nettoyer_texte(html: str) -> str:
    return re.sub(r"\s+", " ", _nettoyer_html(html or "")).strip()


def recherche_litterature(query: str, max_results: int = 10) -> List[Dict[str, str]]:
    """Littérature scientifique : arXiv (API Atom) + Crossref (JSON), parsés en local."""
    _guard_reseau()
    import requests
    resultats: List[Dict[str, str]] = []
    vus = set()
    try:
        url = ("https://export.arxiv.org/api/query?search_query=all:" + quote_plus(f'"{query}"')
               + f"&max_results={max_results}&sortBy=submittedDate&sortOrder=descending")
        r = requests.get(url, timeout=20, headers={"User-Agent": VEILLE_USER_AGENT})
        r.raise_for_status()
        ns = {"a": "http://www.w3.org/2005/Atom"}
        root = ET.fromstring(r.content)
        for entry in root.findall("a:entry", ns):
            titre = _nettoyer_texte(entry.findtext("a:title", "", ns))
            lien, pdf = "", ""
            for link in entry.findall("a:link", ns):
                href = link.get("href") or ""
                if link.get("type") == "application/pdf" or link.get("title") == "pdf":
                    pdf = pdf or href
                elif link.get("rel") == "alternate":
                    lien = lien or href
            lien = lien or (entry.findtext("a:id", "", ns) or "")
            auteurs = ", ".join(
                (a.findtext("a:name", "", ns) or "").strip()
                for a in entry.findall("a:author", ns) if a.findtext("a:name", "", ns)
            )
            cle = (titre or lien).lower()
            if not cle or cle in vus:
                continue
            vus.add(cle)
            resultats.append({
                "type": "litterature", "source": "arxiv", "titre": titre, "url": lien,
                "pdf": pdf, "auteurs": auteurs,
                "date": (entry.findtext("a:published", "", ns) or "")[:10],
                "resume": _nettoyer_texte(entry.findtext("a:summary", "", ns))[:500],
                "requete": query,
            })
    except Exception as e:
        logger.info("arXiv indisponible (%s)", e)
    try:
        url = ("https://api.crossref.org/works?query.bibliographic=" + quote_plus(query)
               + f"&rows={max_results}&sort=published&order=desc")
        r = requests.get(url, timeout=20,
                         headers={"User-Agent": VEILLE_USER_AGENT + " (mailto:hermes-local)"})
        r.raise_for_status()
        for item in r.json().get("message", {}).get("items", []):
            titre = _nettoyer_texte((item.get("title") or [""])[0])
            doi = item.get("DOI") or ""
            lien = item.get("URL") or (f"https://doi.org/{doi}" if doi else "")
            auteurs = ", ".join(
                " ".join(filter(None, [a.get("given", ""), a.get("family", "")]))
                for a in item.get("author", [])
            )
            issued = (item.get("issued", {}).get("date-parts") or [[None]])[0]
            date = "-".join(str(p) for p in issued if p)[:10]
            pdf = ""
            for link in item.get("link", []):
                if link.get("content-type") == "application/pdf" or str(link.get("URL", "")).lower().endswith(".pdf"):
                    pdf = link.get("URL", "")
                    break
            cle = (titre or lien).lower()
            if not cle or cle in vus:
                continue
            vus.add(cle)
            resultats.append({
                "type": "litterature", "source": "crossref", "titre": titre, "url": lien,
                "pdf": pdf, "auteurs": auteurs, "date": date,
                "resume": _nettoyer_texte(item.get("abstract") or "")[:500],
                "requete": query,
            })
    except Exception as e:
        logger.info("Crossref indisponible (%s)", e)
    return resultats[:max_results]


def recherche_actus(query: str, max_results: int = 10,
                    flux: Optional[List[str]] = None) -> List[Dict[str, str]]:
    """Actualités : recherche web (DuckDuckGo) + flux RSS/Atom optionnels du sujet."""
    _guard_reseau()
    from web import search_web
    resultats: List[Dict[str, str]] = []
    vus = set()
    for r in search_web(query, max_results=max_results):
        if not r.get("url") or r["url"] in vus:
            continue
        vus.add(r["url"])
        resultats.append({
            "type": "actus", "source": "web", "titre": r.get("titre", ""), "url": r["url"],
            "pdf": "", "auteurs": "", "date": "", "resume": "", "requete": query,
        })
    for url_flux in flux or []:
        try:
            for item in fetch_flux(url_flux, max_items=max_results):
                lien = item.get("lien", "")
                if not lien or lien in vus:
                    continue
                vus.add(lien)
                resultats.append({
                    "type": "actus", "source": "rss", "titre": item.get("titre", ""),
                    "url": lien, "pdf": "", "auteurs": "",
                    "date": (item.get("date") or "")[:10],
                    "resume": item.get("resume", "")[:500], "requete": query,
                })
        except Exception as e:
            logger.info("Flux %s indisponible (%s)", url_flux, e)
    return resultats[:max_results]


def recherche_documents(query: str, max_results: int = 10) -> List[Dict[str, str]]:
    """Documents téléchargeables : recherche web DuckDuckGo avec opérateur filetype:pdf."""
    _guard_reseau()
    from web import search_web
    resultats: List[Dict[str, str]] = []
    for r in search_web(f"{query} filetype:pdf", max_results=max_results):
        url = r.get("url", "")
        if not url:
            continue
        resultats.append({
            "type": "documents", "source": "web", "titre": r.get("titre", ""), "url": url,
            "pdf": url if url.lower().split("?")[0].endswith(".pdf") else "",
            "auteurs": "", "date": "", "resume": "", "requete": query,
        })
    return resultats


def telecharger_document(url: str, dossier, max_bytes: int = DEFAULT_MAX_DOWNLOAD_BYTES,
                         timeout: int = 30) -> Path:
    """Télécharge un document (taille limitée) dans `dossier`. Retourne le chemin local.

    Garde-fou : en mode local-only, refuse tout appel réseau. Si le fichier existe
    déjà (même nom), il est réutilisé sans nouvel appel réseau.
    """
    _guard_reseau()
    import requests
    if not re.match(r"^https?://", url, re.IGNORECASE):
        raise ValueError(f"URL invalide (http/https attendu) : {url}")
    dossier = Path(dossier)
    dossier.mkdir(parents=True, exist_ok=True)
    nom = re.sub(r"[^A-Za-z0-9._-]", "_", unquote(urlparse(url).path.rstrip("/").split("/")[-1] or ""))[:120]
    if not nom or "." not in nom:
        nom = (nom or "document") + ".bin"
    cible = dossier / nom
    if cible.exists() and cible.stat().st_size > 0:
        return cible
    r = requests.get(url, timeout=timeout, headers={"User-Agent": VEILLE_USER_AGENT}, stream=True)
    r.raise_for_status()
    contenu = b""
    for chunk in r.iter_content(chunk_size=65536):
        contenu += chunk
        if len(contenu) > max_bytes:
            raise ValueError(f"Document trop volumineux (> {max_bytes} octets) : {url}")
    if not contenu:
        raise ValueError(f"Document vide : {url}")
    cible.write_bytes(contenu)
    return cible


class Veille:
    """Signets résumés + sujets de veille internet, en JSON local."""

    def __init__(self, db_path: Optional[Path] = None, sujets_path: Optional[Path] = None):
        self.db_path = Path(db_path or DEFAULT_FILE)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.signets: List[Dict[str, Any]] = []
        self._load()
        self.sujets_path = Path(sujets_path or DEFAULT_SUJJETS_FILE)
        self.sujets_path.parent.mkdir(parents=True, exist_ok=True)
        self.sujets: List[Dict[str, Any]] = []
        self._load_sujets()

    def _load(self) -> None:
        if self.db_path.exists():
            try:
                self.signets = json.loads(self.db_path.read_text(encoding="utf-8")).get("signets", [])
            except json.JSONDecodeError as e:
                logger.error("Signets illisibles (%s), démarrage à vide", e)
                self.signets = []

    def _save(self) -> None:
        self.db_path.write_text(
            json.dumps({"signets": self.signets}, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

    def _load_sujets(self) -> None:
        if self.sujets_path.exists():
            try:
                self.sujets = json.loads(self.sujets_path.read_text(encoding="utf-8")).get("sujets", [])
            except json.JSONDecodeError as e:
                logger.error("Sujets illisibles (%s), démarrage à vide", e)
                self.sujets = []

    def _save_sujets(self) -> None:
        self.sujets_path.write_text(
            json.dumps({"sujets": self.sujets}, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

    def ajouter_signet(self, url: str, titre: Optional[str] = None,
                       tags: Optional[List[str]] = None, resumer: bool = True) -> Dict[str, Any]:
        """Ajoute un signet ; récupère et résume la page si resumer=True."""
        from web import fetch_url
        texte, source = "", "indisponible"
        resume = ""
        if resumer:
            try:
                texte = fetch_url(url, max_bytes=500_000)
                source = "fetch"
                if texte.strip():
                    resume, _ = ia_manager.generate(
                        "Résume cet article en 3 phrases en français :\n\n" + texte[:4000],
                        temperature=0.2
                    )
            except Exception as e:
                logger.info("Résumé du signet indisponible (%s)", e)
        signet = {
            "id": uuid.uuid4().hex[:8],
            "url": url,
            "titre": titre or url,
            "resume": resume or "",
            "source": source,
            "tags": tags or [],
            "date": datetime.now().isoformat(timespec="seconds")
        }
        self.signets.append(signet)
        self._save()
        if texte.strip():
            self._dernier_texte = texte
        return signet

    def list(self, tag: Optional[str] = None) -> List[Dict[str, Any]]:
        res = self.signets
        if tag:
            res = [s for s in res if tag in s.get("tags", [])]
        return sorted(res, key=lambda s: s.get("date", ""), reverse=True)

    def get(self, signet_id: str) -> Optional[Dict[str, Any]]:
        for s in self.signets:
            if s["id"] == signet_id or s["id"].startswith(signet_id):
                return s
        return None

    def supprimer(self, signet_id: str) -> bool:
        s = self.get(signet_id)
        if not s:
            return False
        self.signets.remove(s)
        self._save()
        return True

    def ingest_kb(self, collection: str = VEILLE_COLLECTION) -> int:
        """Pousse les signets (titre + résumé + url) dans la base de connaissances."""
        from knowledge_base import KnowledgeBase
        kb = KnowledgeBase(collection=collection)
        n = 0
        for s in self.signets:
            texte = f"{s['titre']}\n{s['url']}\n{s.get('resume', '')}"
            if texte.strip():
                kb.add_text(texte, source=f"signet:{s['id']}", metadata={"url": s["url"]})
                n += 1
        return n

    def ajouter_sujet(self, nom: str, requetes: List[str],
                      types: Optional[List[str]] = None,
                      flux: Optional[List[str]] = None,
                      tags: Optional[List[str]] = None) -> Dict[str, Any]:
        """Définit un sujet de veille (nom + requêtes + types + flux RSS optionnels)."""
        requetes = [r.strip() for r in (requetes or []) if r and r.strip()]
        if not nom or not nom.strip():
            raise ValueError("Un sujet exige un nom")
        if not requetes:
            raise ValueError("Un sujet exige au moins une requête de recherche")
        types = [t for t in (types or list(TYPES_VEILLE)) if t in TYPES_VEILLE] or list(TYPES_VEILLE)
        sujet = {
            "id": uuid.uuid4().hex[:8],
            "nom": nom.strip(),
            "requetes": requetes,
            "types": types,
            "flux": [f for f in (flux or []) if f],
            "tags": list(tags or []),
            "date_creation": datetime.now().isoformat(timespec="seconds"),
            "dernier_run": None,
            "resultats": [],
        }
        self.sujets.append(sujet)
        self._save_sujets()
        return sujet

    def list_sujets(self) -> List[Dict[str, Any]]:
        return sorted(self.sujets, key=lambda s: s.get("date_creation", ""), reverse=True)

    def get_sujet(self, sujet_id: str) -> Optional[Dict[str, Any]]:
        for s in self.sujets:
            if s["id"] == sujet_id or s["id"].startswith(sujet_id):
                return s
        return None

    def supprimer_sujet(self, sujet_id: str) -> bool:
        s = self.get_sujet(sujet_id)
        if not s:
            return False
        self.sujets.remove(s)
        self._save_sujets()
        return True

    def dossier_sujet(self, sujet: Dict[str, Any]) -> Path:
        """Dossier de téléchargement des documents d'un sujet."""
        return Path(DEFAULT_DOWNLOADS_DIR) / _slug(sujet["nom"])

    def executer_sujet(self, sujet_id: str, types: Optional[List[str]] = None,
                       max_par_type: int = DEFAULT_MAX_PAR_TYPE,
                       telecharger: bool = False, resumer: bool = False,
                       kb_collection: Optional[str] = None,
                       max_bytes: int = DEFAULT_MAX_DOWNLOAD_BYTES) -> Dict[str, Any]:
        """Lance la veille d'un sujet : recherche par requête et par type, dédoublonne
        par URL, télécharge éventuellement les documents, résume (IA locale) et/ou
        ingère dans la KB. Retourne un récapitulatif."""
        sujet = self.get_sujet(sujet_id)
        if not sujet:
            raise ValueError(f"Sujet introuvable : {sujet_id}")
        types = [t for t in (types or sujet.get("types") or list(TYPES_VEILLE)) if t in TYPES_VEILLE]
        nouveaux: List[Dict[str, Any]] = []
        telecharges: List[str] = []
        deja = {r.get("url") for r in sujet.get("resultats", []) if r.get("url")}
        for requete in sujet["requetes"]:
            for type_veille in types:
                if type_veille == "litterature":
                    trouves = recherche_litterature(requete, max_par_type)
                elif type_veille == "actus":
                    trouves = recherche_actus(requete, max_par_type, flux=sujet.get("flux"))
                else:
                    trouves = recherche_documents(requete, max_par_type)
                for res in trouves:
                    url = res.get("url") or res.get("pdf")
                    if not url or url in deja:
                        continue
                    deja.add(url)
                    res["date_vu"] = datetime.now().isoformat(timespec="seconds")
                    if telecharger:
                        cible_url = res.get("pdf") or url
                        try:
                            res["fichier"] = str(telecharger_document(
                                cible_url, self.dossier_sujet(sujet), max_bytes=max_bytes))
                            telecharges.append(res["fichier"])
                        except Exception as e:
                            logger.info("Téléchargement impossible (%s) : %s", cible_url, e)
                    if resumer and not res.get("resume"):
                        try:
                            from web import fetch_url
                            texte = fetch_url(url, max_bytes=500_000)
                            if texte.strip():
                                res["resume"], _ = ia_manager.generate(
                                    "Résume cet article en 3 phrases en français :\n\n" + texte[:4000],
                                    temperature=0.2
                                )
                        except Exception as e:
                            logger.info("Résumé indisponible (%s)", e)
                    sujet.setdefault("resultats", []).append(res)
                    nouveaux.append(res)
        sujet["dernier_run"] = datetime.now().isoformat(timespec="seconds")
        self._save_sujets()
        kb_ingeres = self._ingest_resultats_kb(sujet, kb_collection) if kb_collection else 0
        return {
            "id": sujet["id"], "sujet": sujet["nom"],
            "nouveaux": len(nouveaux), "total": len(sujet.get("resultats", [])),
            "telecharges": telecharges, "kb_ingeres": kb_ingeres,
            "resultats": nouveaux,
        }

    def _ingest_resultats_kb(self, sujet: Dict[str, Any], collection: str) -> int:
        """Pousse les résultats d'un sujet dans la KB : fichiers téléchargés via
        add_file, pages web (titre + url + résumé) via add_text."""
        from knowledge_base import KnowledgeBase
        kb = KnowledgeBase(collection=collection)
        n = 0
        for res in sujet.get("resultats", []):
            meta = {"url": res.get("url", ""), "sujet": sujet["nom"], "type": res.get("type", "")}
            if res.get("fichier"):
                try:
                    kb.add_file(res["fichier"], metadata=meta)
                    n += 1
                    continue
                except Exception as e:
                    logger.info("Ingestion fichier KO (%s) : %s", res["fichier"], e)
            texte = f"{res.get('titre', '')}\n{res.get('url', '')}\n{res.get('resume', '')}"
            if texte.strip():
                kb.add_text(texte, source=f"veille:{sujet['id']}", metadata=meta)
                n += 1
        return n

    def chercher(self, requete: str, types: Optional[List[str]] = None,
                 max_par_type: int = DEFAULT_MAX_PAR_TYPE,
                 telecharger: bool = False, resumer: bool = False,
                 dossier: Optional[Path] = None,
                 max_bytes: int = DEFAULT_MAX_DOWNLOAD_BYTES) -> List[Dict[str, Any]]:
        """Recherche ponctuelle sans sujet enregistré (défini à l'utilisation)."""
        types = [t for t in (types or list(TYPES_VEILLE)) if t in TYPES_VEILLE]
        resultats: List[Dict[str, Any]] = []
        dossier = Path(dossier) if dossier else Path(DEFAULT_DOWNLOADS_DIR) / _slug(requete)
        for type_veille in types:
            if type_veille == "litterature":
                trouves = recherche_litterature(requete, max_par_type)
            elif type_veille == "actus":
                trouves = recherche_actus(requete, max_par_type)
            else:
                trouves = recherche_documents(requete, max_par_type)
            for res in trouves:
                if telecharger:
                    try:
                        res["fichier"] = str(telecharger_document(
                            res.get("pdf") or res.get("url", ""), dossier, max_bytes=max_bytes))
                    except Exception as e:
                        logger.info("Téléchargement impossible (%s) : %s", res.get("url"), e)
                if resumer and not res.get("resume"):
                    try:
                        from web import fetch_url
                        texte = fetch_url(res.get("url", ""), max_bytes=500_000)
                        if texte.strip():
                            res["resume"], _ = ia_manager.generate(
                                "Résume cet article en 3 phrases en français :\n\n" + texte[:4000],
                                temperature=0.2
                            )
                    except Exception as e:
                        logger.info("Résumé indisponible (%s)", e)
                resultats.append(res)
        return resultats

    def stats(self) -> Dict[str, Any]:
        return {"total": len(self.signets), "db_path": str(self.db_path),
                "sujets": len(self.sujets), "sujets_path": str(self.sujets_path)}
