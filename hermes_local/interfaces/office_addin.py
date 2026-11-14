"""
Complément Office (task pane) de Hermes Local.

Le complément (dossier `addins/`, servi par server.py en loopback) s'ouvre
dans un volet latéral de Word/Excel/PowerPoint 2019 Pro Plus (Office.js,
sideload du manifeste) :
1. il lit la sélection du document (Document.getSelectedDataAsync),
2. il envoie la consigne à POST /api/office/assist (token requis),
3. il réinsère la réponse dans le document (Document.setSelectedDataAsync).
Aucune donnée ne quitte la machine : le volet est servi par le serveur
loopback 127.0.0.1, donc same-origin (pas de CORS).

- build_manifest() : génère le manifeste Office XML (task pane, sideload)
- assist() : applique une consigne sur la sélection du document (chat local)
- fetch_office_js() : télécharge office.js en local (addins/office.js) pour
  un fonctionnement entièrement hors-ligne (réseau sur appel explicite)

Compatibilité : Python 3.12+
"""

import logging
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

ADDIN_DIR = Path(__file__).resolve().parents[2] / "addins"

# Liste blanche des fichiers statiques servis sur GET /addin/<nom>
ADDIN_FILES: Dict[str, str] = {
    "hermes.html": "text/html; charset=utf-8",
    "office.js": "application/javascript; charset=utf-8",
    "icon-32.png": "image/png",
    "icon-80.png": "image/png",
}

OFFICE_JS_URL = "https://appsforoffice.microsoft.com/lib/1/hosted/office.js"

ADDIN_GUID = "7a2e4c6b-1d3f-4a5b-8c9e-0f1a2b3c4d5e"

# app CLI -> (Host Name du manifeste, nom d'app Office pour les messages)
HOSTS = {
    "word": ("Document", "Word"),
    "excel": ("Workbook", "Excel"),
    "powerpoint": ("Presentation", "PowerPoint"),
}

SYSTEM_PROMPT = (
    "Tu es Hermes, l'assistant intégré au document Office de l'utilisateur. "
    "On te fournit une consigne et, s'il y en a une, le texte sélectionné dans le document. "
    "Réponds UNIQUEMENT par le texte final destiné au document (sans explication, sans balise markdown), "
    "sauf si la consigne demande explicitement une explication ou une liste de questions. "
    "Texte concis, en français sauf consigne contraire."
)


def safe_addin_path(name: str) -> Optional[Path]:
    """Résout un fichier statique du complément (liste blanche, jamais de traversal)."""
    if not name or name != Path(name).name or "/" in name or "\\" in name:
        return None
    if name not in ADDIN_FILES:
        return None
    p = (ADDIN_DIR / name).resolve()
    if p.parent != ADDIN_DIR.resolve() or not p.is_file():
        return None
    return p


def build_manifest(app: str = "word", host: str = "127.0.0.1",
                   port: Optional[int] = None) -> str:
    """Manifeste Office (task pane) pour le sideload dans Office 2019 Pro Plus."""
    if app not in HOSTS:
        raise ValueError(f"app inconnue : {app} (voir : {', '.join(sorted(HOSTS))})")
    if host not in ("127.0.0.1", "localhost"):
        raise ValueError("host loopback uniquement (127.0.0.1 / localhost)")
    port = Config.LOCAL_API_PORT if port is None else port
    host_name, app_name = HOSTS[app]
    base = f"http://{host}:{port}"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<OfficeApp xmlns="http://schemas.microsoft.com/office/appforoffice/1.1"
           xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
           xmlns:bt="http://schemas.microsoft.com/office/officeappbasictypes/1.0"
           xsi:type="TaskPaneApp">
  <Id>{ADDIN_GUID}</Id>
  <Version>1.0.0</Version>
  <ProviderName>Hermes Local</ProviderName>
  <DefaultLocale>fr-FR</DefaultLocale>
  <DisplayName DefaultValue="Hermes"/>
  <Description DefaultValue="Assistant Hermes Local dans le volet {app_name} (100 % local : serveur loopback 127.0.0.1, token requis)."/>
  <IconUrl DefaultValue="{base}/addin/icon-32.png"/>
  <HighResolutionIconUrl DefaultValue="{base}/addin/icon-80.png"/>
  <SupportUrl DefaultValue="{base}/"/>
  <AppDomains>
    <AppDomain>{base}</AppDomain>
  </AppDomains>
  <Hosts>
    <Host Name="{host_name}"/>
  </Hosts>
  <DefaultSettings>
    <SourceLocation DefaultValue="{base}/addin/hermes.html"/>
  </DefaultSettings>
  <Permissions>ReadWriteDocument</Permissions>
</OfficeApp>
"""


def build_messages(consigne: str, selection: str = "",
                   historique: Optional[List[Dict[str, str]]] = None) -> List[Dict[str, str]]:
    """Construit les messages de chat : system + historique (user/assistant) + consigne/sélection."""
    messages: List[Dict[str, str]] = [{"role": "system", "content": SYSTEM_PROMPT}]
    for m in historique or []:
        if not isinstance(m, dict):
            continue
        role, content = m.get("role"), m.get("content")
        if role in ("user", "assistant") and content:
            messages.append({"role": role, "content": str(content)})
    if selection and selection.strip():
        user = f"Consigne : {consigne}\n\nTexte sélectionné dans le document :\n{selection}"
    else:
        user = f"Consigne : {consigne}\n\n(Aucun texte sélectionné dans le document.)"
    messages.append({"role": "user", "content": user})
    return messages


def assist(consigne: str, selection: str = "",
           historique: Optional[List[Dict[str, str]]] = None,
           model: Optional[str] = None, temperature: float = 0.4
           ) -> Tuple[Optional[str], str]:
    """Applique une consigne sur la sélection du document (chat local + fallback habituel)."""
    from hermes_local.core.ia_local import ia_manager
    if not consigne or not consigne.strip():
        raise ValueError("consigne vide")
    return ia_manager.chat(build_messages(consigne, selection, historique),
                           model=model, temperature=temperature)


def fetch_office_js(dest: Optional[Path] = None) -> Path:
    """Télécharge office.js en local (addins/office.js). Réseau sur appel explicite uniquement."""
    dest = Path(dest or ADDIN_DIR / "office.js")
    logger.info("Téléchargement de office.js (appel explicite, une seule fois)")
    with urllib.request.urlopen(OFFICE_JS_URL, timeout=60) as r:
        data = r.read()
    if len(data) < 100_000 or b"Office" not in data[:200_000]:
        raise RuntimeError("téléchargement office.js invalide (contenu inattendu)")
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(data)
    return dest
