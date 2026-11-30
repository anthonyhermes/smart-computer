"""
Moteur de tri strict des documents ingérés (Hermes Local).

Complément de `ingestion.py` (`cli.py ingest`) : ici AUCUN dossier n'est créé
et AUCUN document n'est indexé sans validation explicite. Hermes (la CLI
`tri`) est le seul point d'entrée pour créer et valider catégories et
sous-catégories — l'IA locale ne fait jamais "improviser" un dossier à partir
d'un mot-clé isolé.

Décision en deux niveaux, avec les MÊMES seuils de doute à chaque niveau :
    1. ESPACE pro vs privé (si les deux meilleurs scores d'espace sont proches
       -> doute, état "a_valider") ;
    2. axe Projet > Personne > Thème DANS l'espace retenu pour le chemin
       physique (les autres axes partent en métadonnées/tags).

Priorisation des règles :
    1. règles personnalisées utilisateur (regles_classement.json, prioritaires)
    2. règles métiers par défaut (REGLES de ingestion.py)
    3. correspondance claire avec un contact ou un projet connu
       (ContactManager / ProjectManager + dossiers Personnes/Projets validés)
    4. validation explicite si doute (état "a_valider")
    5. proposition de nouvelle catégorie (état "nouvelle_categorie")
    6. sinon catégorie de secours "autres" (dossier existant, jamais créé à la volée)

Seuils (Config, à CALIBRER sur un échantillon annoté de vrais documents — la
distribution des scores est journalisée dans tri/scores.jsonl pour retuner) :
    - TRI_MIN_CONFIDENCE (0.75) / TRI_MIN_SCORE_GAP (0.15) : valables pour le
      niveau espace ; par axe, TRI_MIN_CONFIDENCE_AXE (projet/personne 0.60,
      theme 0.75) — un match exact sur un contact connu est plus fiable qu'un
      match flou sur un thème ;
    - TRI_SENSIBLE_MIN_SCORE (0.3) : DÉCOUPLÉ du seuil de confiance — détection
      des sensibles à haute sensibilité (rappel) : un seul mot-clé sensible
      suffit à protéger (verrouille/), quel que soit le score de classement.

Comportement strict en cas de doute :
    - aucun dossier n'est ajouté sans validation
    - aucune écriture dans un dossier non confirmé
    - aucun document n'est indexé tant qu'il n'est pas validé
    - le document reste dans le sas `tri/attente/validation/` (verrouillé
      chmod 700, non indexé, sidecar .tri.json avec le POURQUOI du doute :
      candidats et scores) — un fichier en attente reste INTACT (nom
      d'origine conservé ; le renommage n'a lieu qu'à la validation/placement
      final) ; idem pour le scheduler / jobs automatiques
    - cycle de vie du sas : TTL (TRI_ATTENTE_TTL_JOURS, 30 j) avec alerte, et
      `cli.py tri purger` déplace les documents expirés vers prive/autres
      (secours) — jamais de suppression automatique

Catégories sensibles (fiscal / banque / paie / médical) : la protection
existante est appliquée DÈS l'analyse du sas (verrouille/ ou .enc), jamais de
séjour non protégé dans attente/validation/ ; analyse 100 % locale, aucun nom
de fichier ni contenu en clair dans les logs (hash uniquement).

Nommage des fichiers cibles : AAAA-MM-JJ_Categorie_Emetteur.ext — date du
document si trouvée dans le contenu (métadonnée date_source="document"),
SINON date d'ingestion marquée date_source="ingestion" ; collision -> suffixe
_02, _03... et nom d'origine conservé en métadonnée (nom_original).

Déduplication SHA-256 (registre persistant tri/indexes.json, survit aux
redémarrages) :
    - stabilité du fichier vérifiée AVANT le hash (anti hash prématuré :
      fichier encore en cours d'écriture -> laissé dans l'entrée, réessayé au
      prochain passage) ;
    - un document validé puis déplacé depuis le sas est indexé EXACTEMENT une
      fois, sans réveiller le détecteur de nouveaux fichiers ;
    - vrai doublon (même contenu, autre contexte) : politique explicite =
      copie conservée avec suffixe de collision + référence croisée
      (doublon_de), indexée une seule fois.

Auditabilité : chaque décision (auto ou validée) est journalisée dans
tri/decisions.jsonl (règle, scores, seuils, version TRI_VERSION, destination).
Boucle de retour : `cli.py tri reclasser` déplace un document déjà classé vers
un dossier existant (avec mise à jour du registre) et peut alimenter
regles_classement.json (mots-clés fournis explicitement).

Structure cible :
    espace_pro/documents/Clients/<Prenom Nom>/
    espace_pro/documents/Projets/<Nom>/
    espace_prive/Personnes/<Nom>/<Identite|Banque_Fiscal|Sante|Paie>/
    espace_prive/Projets/<Nom>/
    tri/attente/validation/          (sas)

États : "classe", "a_valider", "attente", "nouvelle_categorie".

Compatibilité : Python 3.12+
"""

import json
import logging
import re
import shutil
import os
import time
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config
from hermes_local.core.safe_path import assert_within, PathTraversalError
from hermes_local.knowledge import ingestion
from hermes_local.knowledge.ner import RE_DATE
from hermes_local.knowledge.recherche import score_mots_cles

logger = logging.getLogger(__name__)

TRI_VERSION = "tri-strict/1"

# États du tri strict
ETAT_CLASSE = "classe"
ETAT_A_VALIDER = "a_valider"
ETAT_ATTENTE = "attente"
ETAT_NOUVELLE_CATEGORIE = "nouvelle_categorie"
ETATS = (ETAT_CLASSE, ETAT_A_VALIDER, ETAT_ATTENTE, ETAT_NOUVELLE_CATEGORIE)

# Axes de classement et priorité d'arbitrage pour le chemin physique :
# Projet > Personne > Thème (les autres axes partent en métadonnées/tags)
AXE_PROJET = "projet"
AXE_PERSONNE = "personne"
AXE_THEME = "theme"
PRIORITE_AXES = (AXE_PROJET, AXE_PERSONNE, AXE_THEME)

# Sous-dossiers standards imposés sous chaque dossier Personne (espace privé)
SOUS_DOSSIERS_PERSONNE = ("Identite", "Banque_Fiscal", "Sante", "Paie")
CATEGORIE_VERS_SOUS_DOSSIER = {
    "administratif": "Identite",
    "fiscal": "Banque_Fiscal",
    "banque": "Banque_Fiscal",
    "finances": "Banque_Fiscal",
    "paie": "Paie",
    "medical": "Sante",
}

# Catégorie de secours (règle n°6) : dossier existant, jamais créé à la volée
CATEGORIE_SECOURS = "autres"

_MOIS_FR = {
    "janvier": 1, "février": 2, "fevrier": 2, "mars": 3, "avril": 4, "mai": 5,
    "juin": 6, "juillet": 7, "août": 8, "aout": 8, "septembre": 9,
    "octobre": 10, "novembre": 11, "décembre": 12, "decembre": 12,
}


@dataclass
class Candidat:
    """Un dossier connu proposé pour un document (score de confiance 0..1)."""
    axe: str            # projet | personne | theme
    espace: str         # pro | prive
    categorie: str
    cible: str          # nom du projet / de la personne / de la catégorie
    score: float
    sensible: bool = False
    source: str = ""    # regle_perso | regle_defaut | contact | projet | dossier_connu | secours

    def to_dict(self) -> Dict[str, Any]:
        return {"axe": self.axe, "espace": self.espace, "categorie": self.categorie,
                "cible": self.cible, "score": round(self.score, 4),
                "sensible": self.sensible, "source": self.source}


# ============================================================================
# Utilitaires
# ============================================================================

def _slug_dossier(nom: str) -> str:
    """Nom de dossier lisible (accents et espaces conservés, ex. 'Jean Dupont')."""
    nom = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "", str(nom or "")).strip().strip(".")
    return nom or "sans-nom"


def _slug_fichier(part: str) -> str:
    """Part de nom de fichier : espaces -> '_', caractères posix sûrs uniquement."""
    return re.sub(r"\s+", "_", _slug_dossier(part))


def sha256_fichier(path) -> str:
    import hashlib
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def fichier_stable(path, delai: Optional[float] = None) -> bool:
    """Vrai si le fichier n'est plus en cours d'écriture (taille + mtime inchangés
    pendant `delai` secondes) — évite de hasher un drop/synchro cloud en cours."""
    path = Path(path)
    if delai is None:
        delai = Config.TRI_FICHIER_STABLE_S
    try:
        s1 = (path.stat().st_size, path.stat().st_mtime_ns)
    except OSError:
        return False
    if delai > 0:
        time.sleep(delai)
    try:
        s2 = (path.stat().st_size, path.stat().st_mtime_ns)
    except OSError:
        return False
    return s1 == s2


def _parse_date(s: str) -> Optional[str]:
    """'2025-03-14' / '14/03/2025' / '14 mars 2025' -> 'AAAA-MM-JJ' (ou None)."""
    s = s.strip()
    m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", s)
    if m:
        return s
    m = re.fullmatch(r"(\d{1,2})[/.](\d{1,2})[/.](\d{2,4})", s)
    if m:
        j, mo, a = int(m.group(1)), int(m.group(2)), int(m.group(3))
        if a < 100:
            a += 2000
        try:
            return datetime(a, mo, j).strftime("%Y-%m-%d")
        except ValueError:
            return None
    m = re.fullmatch(r"(\d{1,2})\s+([a-zéû]+)\s+(\d{4})", s, re.IGNORECASE)
    if m and m.group(2).lower() in _MOIS_FR:
        try:
            return datetime(int(m.group(3)), _MOIS_FR[m.group(2).lower()],
                            int(m.group(1))).strftime("%Y-%m-%d")
        except ValueError:
            return None
    return None


def date_document(texte: str, path) -> tuple:
    """(date, source) : première date trouvée dans le contenu -> source
    "document" ; sinon date d'INGESTION (maintenant), marquée "ingestion"."""
    for m in RE_DATE.finditer(texte or ""):
        d = _parse_date(m.group(1))
        if d:
            return d, "document"
    return datetime.now().strftime("%Y-%m-%d"), "ingestion"


def nom_fichier_normalise(path, texte: str = "", categorie: str = "",
                          emetteur: str = "", date: Optional[str] = None) -> str:
    """Nom cible normalisé : AAAA-MM-JJ_Categorie_Emetteur.ext"""
    path = Path(path)
    d = date or date_document(texte, path)[0]
    cat = _slug_fichier(str(categorie or "document").replace("/", "-"))
    em = _slug_fichier(emetteur or path.stem)
    return f"{d}_{cat}_{em}{path.suffix.lower()}"


def _eviter_collision(dest: Path) -> Path:
    """Collision -> suffixe _02, _03... (le nom d'origine reste en métadonnée)."""
    if not dest.exists():
        return dest
    i = 2
    while True:
        cand = dest.with_name(f"{dest.stem}_{i:02d}{dest.suffix}")
        if not cand.exists():
            return cand
        i += 1


# ============================================================================
# Registre SHA-256 persistant (dédup / idempotence post-validation)
# ============================================================================

# Registre SHA-256 tenu EN MÉMOIRE (rechargé depuis le disque si le chemin
# change) : le JSON grossit jusqu'à plusieurs Mo sur les gros lots, le
# re-parser à chaque appel (deja_indexe appelé plusieurs fois par fichier)
# et le réécrire intégralement + fsync + backup .bak à CHAQUE marquage
# coûtaient un O(n²) d'I/O qui ralentissait voire tuait les gros runs.
_INDEX_CACHE: Dict[str, Any] = {}
_INDEX_CACHE_PATH: Optional[str] = None
_INDEX_DIRTY: int = 0


def _charger_index() -> Dict[str, Any]:
    global _INDEX_CACHE, _INDEX_CACHE_PATH, _INDEX_DIRTY
    key = str(Path(Config.TRI_INDEX_FILE))
    if _INDEX_CACHE_PATH != key:
        data: Dict[str, Any] = {}
        p = Path(key)
        if p.is_file():
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
                if not isinstance(data, dict):
                    data = {}
            except (json.JSONDecodeError, OSError) as e:
                logger.warning("Registre d'index tri illisible (%s) : %s", p, e)
                data = {}
        _INDEX_CACHE = data
        _INDEX_CACHE_PATH = key
        _INDEX_DIRTY = 0
    return _INDEX_CACHE


def flush_index() -> None:
    """Flush le registre sur disque (atomique : tmp + fsync + replace, backup
    .bak). Appelé tous les Config.TRI_INDEX_FLUSH_EVERY marquages et en fin
    de run — un SIGKILL ne perd plus qu'au pire les toutes dernières entrées."""
    global _INDEX_DIRTY
    if _INDEX_DIRTY <= 0:
        return
    p = Path(Config.TRI_INDEX_FILE)
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(_INDEX_CACHE, f, ensure_ascii=False, indent=2)
        f.flush()
        os.fsync(f.fileno())
    if p.exists():
        shutil.copy2(p, p.with_suffix(p.suffix + ".bak"))
    os.replace(tmp, p)
    _INDEX_DIRTY = 0


def deja_indexe(hash_: str) -> Optional[Dict[str, Any]]:
    return _charger_index().get(hash_)


def marquer_indexe(hash_: str, destination, meta: Optional[Dict[str, Any]] = None,
                   flush: bool = False) -> None:
    """Enregistre le hash -> destination(s). Persistant (fichier JSON sous tri/) :
    survit aux redémarrages. Un vrai doublon (même contenu, autre contexte) est
    conservé en copie avec référence croisée : on ajoute la destination à la
    liste sans réindexer. Le fichier n'est réécrit que tous les
    Config.TRI_INDEX_FLUSH_EVERY marquages (ou flush=True / fin de run)."""
    global _INDEX_DIRTY
    index = _charger_index()
    entry = index.get(hash_) or {"ts": datetime.now().isoformat(timespec="seconds")}
    dests = entry.setdefault("destinations", [])
    if str(destination) not in dests:
        dests.append(str(destination))
    entry["destination"] = dests[0]
    entry.update(meta or {})
    index[hash_] = entry
    _INDEX_DIRTY += 1
    if flush or _INDEX_DIRTY >= getattr(Config, "TRI_INDEX_FLUSH_EVERY", 50):
        flush_index()


# ============================================================================
# Lock mono-runner + garde-fou RAM (les gros lots lancés en parallèle ont
# provoqué des exit 137 / OOM — voir prototype/handoff_status.md)
# ============================================================================

def _pid_vivant(pid: int) -> bool:
    if not isinstance(pid, int) or pid <= 0:
        return False
    if pid == os.getpid():
        return True
    try:
        os.kill(pid, 0)
        return True
    except OSError:
        return False
    except Exception:
        return False


def _acquerir_run_lock():
    """Un seul run de tri à la fois (lock tri/.run.lock avec pid)."""
    if not getattr(Config, "TRI_LOCK", True):
        return None
    lock = Path(Config.TRI_DIR) / ".run.lock"
    lock.parent.mkdir(parents=True, exist_ok=True)
    if lock.is_file():
        try:
            old = json.loads(lock.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            old = {}
        old_pid = old.get("pid")
        if isinstance(old_pid, int) and old_pid != os.getpid() and _pid_vivant(old_pid):
            raise RuntimeError(
                f"Un autre run de tri est en cours (pid {old_pid}, lock {lock}) — un seul "
                "runner à la fois (des exit 137/OOM ont été observés sinon). Attendez la "
                "fin du run, ou supprimez le lock si ce process est mort.")
    lock.write_text(json.dumps({"pid": os.getpid(),
                                 "ts": datetime.now().isoformat(timespec="seconds")}),
                    encoding="utf-8")
    return lock


def _liberer_run_lock(lock) -> None:
    if lock is None:
        return
    try:
        Path(lock).unlink(missing_ok=True)
    except OSError:
        pass


def _ram_libre_go() -> Optional[float]:
    try:
        from hermes_local.systeme.ressources import ram_libre_go
        return ram_libre_go()
    except Exception:
        return None


# ============================================================================
# Journal d'audit (décisions) + distribution des scores (calibration)
# ============================================================================

def _append_jsonl(path, record: Dict[str, Any]) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def _seuils() -> Dict[str, Any]:
    return {"min_confidence": Config.TRI_MIN_CONFIDENCE,
            "min_gap": Config.TRI_MIN_SCORE_GAP,
            "par_axe": dict(getattr(Config, "TRI_MIN_CONFIDENCE_AXE", {})),
            "sensible_min": Config.TRI_SENSIBLE_MIN_SCORE}


def _journaliser(res: Dict[str, Any], valide_par: str = "tri auto") -> None:
    """Auditabilité : chaque décision (auto ou validée) est journalisée avec
    règle, scores, seuils et version de config (tri/decisions.jsonl)."""
    _append_jsonl(Config.TRI_DECISIONS_FILE, {
        "ts": datetime.now().isoformat(timespec="seconds"),
        "version": TRI_VERSION, "valide_par": valide_par,
        "fichier": res.get("fichier"), "nom_original": res.get("nom_original"),
        "hash": res.get("hash"), "etat": res.get("etat"),
        "espace": res.get("espace"), "categorie": res.get("categorie"),
        "sensible": res.get("sensible"), "methode": res.get("methode"),
        "candidat": res.get("candidat"), "scores": res.get("scores"),
        "seuils": res.get("seuils") or _seuils(),
        "destination": res.get("destination"), "erreur": res.get("erreur"),
    })


def _log_scores(res: Dict[str, Any]) -> None:
    """Distribution des scores en production (tri/scores.jsonl) pour calibrer
    et retuner les seuils sur des vrais documents."""
    _append_jsonl(Config.TRI_SCORES_FILE, {
        "ts": datetime.now().isoformat(timespec="seconds"),
        "hash": res.get("hash"), "etat": res.get("etat"),
        "espace": res.get("espace"), "doute_espace": res.get("doute_espace", False),
        "scores": res.get("scores", []), "seuils": res.get("seuils") or _seuils(),
    })


# ============================================================================
# Entités connues (contacts / projets / dossiers déjà validés)
# ============================================================================

def personnes_connues() -> List[Dict[str, str]]:
    """Personnes connues : contacts (pro) + dossiers validés espace_prive/Personnes/."""
    out: List[Dict[str, str]] = []
    try:
        from hermes_local.espaces.contacts import ContactManager
        for c in ContactManager().list():
            nom = " ".join(x for x in (c.prenom, c.nom) if x).strip() or c.nom
            out.append({"nom": nom, "espace": "pro",
                        "texte": " ".join(x for x in (c.prenom, c.nom, c.societe, c.email) if x),
                        "societe": c.societe})
    except Exception as e:
        logger.info("Contacts indisponibles pour le tri : %s", e)
    pers_dir = Config.PRIVE_DIR / "Personnes"
    if pers_dir.is_dir():
        for d in sorted(pers_dir.iterdir()):
            if d.is_dir() and not d.name.startswith("."):
                out.append({"nom": d.name, "espace": "prive", "texte": d.name, "societe": ""})
    return out


def projets_connus() -> List[Dict[str, str]]:
    """Projets connus : ProjectManager (pro) + dossiers validés sous Projets/."""
    out: List[Dict[str, str]] = []
    try:
        from hermes_local.espaces.projets import ProjectManager
        for p in ProjectManager().list():
            out.append({"nom": p.nom, "espace": "pro",
                        "texte": " ".join([p.nom, p.description, " ".join(p.tags)])})
    except Exception as e:
        logger.info("Projets indisponibles pour le tri : %s", e)
    for base, espace in ((Config.PRO_DOCS_DIR, "pro"), (Config.PRIVE_DIR, "prive")):
        proj_dir = base / "Projets"
        if proj_dir.is_dir():
            for d in sorted(proj_dir.iterdir()):
                if d.is_dir() and not d.name.startswith("."):
                    out.append({"nom": d.name, "espace": espace, "texte": d.name})
    return out


# ============================================================================
# Scoring des candidats
# ============================================================================

def _candidats_regles(texte: str, nom_fichier: str) -> List[Candidat]:
    """Règles de classement (perso prioritaires puis défaut) -> axe 'theme'.
    Confiance normalisée 0..1 : 3 mots-clés distincts touchés = 1.0."""
    contenu = ingestion._stems(texte)
    fichier = ingestion._stems(nom_fichier)
    persos = {(r["espace"], r["categorie"]) for r in ingestion.charger_regles_utilisateur()}
    out = []
    for regle in ingestion.toutes_regles():
        touches = 0
        for mot in regle["mots"]:
            tige = mot[:5]
            if any(t.startswith(tige) for t in fichier):
                touches += 3  # mot-clé dans le NOM DE FICHIER = signal fort (marque, client...)
            elif any(t.startswith(tige) for t in contenu):
                touches += 1
        if touches > 0:
            source = "regle_perso" if (regle["espace"], regle["categorie"]) in persos else "regle_defaut"
            out.append(Candidat(
                axe=AXE_THEME, espace=regle["espace"], categorie=regle["categorie"],
                cible=regle["categorie"], score=min(1.0, touches / 3.0),
                sensible=bool(regle.get("sensible")), source=source))
    return out


def _score_entite(nom_entite: str, texte_entite: str, texte: str, nom_fichier: str) -> float:
    """Score 0..1 d'une entité connue (contact/projet) dans le document :
    chevauchement de racines + bonus si le NOM apparaît tel quel."""
    corpus = f"{texte} {nom_fichier}"
    s = score_mots_cles(texte_entite, corpus)
    if nom_entite.strip().lower() in corpus.lower():
        s = max(s, 0.9)
    return min(1.0, s)


def _candidats_entites(texte: str, nom_fichier: str) -> List[Candidat]:
    """Correspondance avec un contact ou un projet connu -> axes projet/personne."""
    out = []
    for p in projets_connus():
        s = _score_entite(p["nom"], p["texte"], texte, nom_fichier)
        if s > 0:
            out.append(Candidat(axe=AXE_PROJET, espace=p["espace"], categorie="projets",
                                cible=p["nom"], score=s, source="projet"))
    for per in personnes_connues():
        s = _score_entite(per["nom"], per["texte"], texte, nom_fichier)
        if s > 0:
            cat = "clients" if per["espace"] == "pro" else CATEGORIE_SECOURS
            out.append(Candidat(axe=AXE_PERSONNE, espace=per["espace"], categorie=cat,
                                cible=per["nom"], score=s,
                                source="contact" if per["espace"] == "pro" else "dossier_connu"))
    return out


# ============================================================================
# Chemins cibles
# ============================================================================

def _chemin_categorie(base: Path, categorie: str) -> Path:
    """Catégorie pouvant contenir des '/' -> sous-dossiers imbriqués
    (ex. 'Anthony/SUEZ/Daikin' -> base/Anthony/SUEZ/Daikin)."""
    parts = [_slug_dossier(p) for p in str(categorie or "").split("/") if str(p).strip()]
    cand = base.joinpath(*parts) if parts else base / "sans-nom"
    return assert_within(base, cand, what="catégorie de tri")  # C183 anti path-traversal


def chemin_cible(c: Candidat) -> Path:
    """Chemin PHYSIQUE du candidat. Les sensibles gardent la protection
    existante : espace_prive/verrouille/<categorie>/."""
    cible = _slug_dossier(c.cible or c.categorie)
    cat = _slug_dossier(c.categorie)
    if c.axe == AXE_PROJET:
        base = Config.PRO_DOCS_DIR if c.espace == "pro" else Config.PRIVE_DIR
        return base / "Projets" / cible
    if c.axe == AXE_PERSONNE:
        if c.espace == "pro":
            return Config.PRO_DOCS_DIR / "Clients" / cible
        sous = CATEGORIE_VERS_SOUS_DOSSIER.get(c.categorie, "")
        p = Config.PRIVE_DIR / "Personnes" / cible
        return p / sous if sous else p
    if c.espace == "pro":
        return _chemin_categorie(Config.PRO_DOCS_DIR, c.categorie)
    if c.sensible:
        return Config.PRIVE_VERROUILLE_DIR / cat
    return _chemin_categorie(Config.PRIVE_DIR, c.categorie)


def _relatif(p: Path) -> str:
    try:
        return str(Path(p).relative_to(Config.BASE_DIR))
    except ValueError:
        return str(p)


def creer_categorie(espace: str, categorie: str, axe: str = AXE_THEME,
                    nom: str = "") -> Path:
    """Point d'entrée Hermes pour CRÉER une catégorie / un dossier nominatif
    (seule façon de créer un dossier : validation explicite, jamais l'IA)."""
    if espace not in ("pro", "prive"):
        raise ValueError("espace invalide (pro|prive)")
    if axe not in PRIORITE_AXES:
        raise ValueError(f"axe invalide ({'|'.join(PRIORITE_AXES)})")
    c = Candidat(axe=axe, espace=espace, categorie=categorie,
                 cible=nom or categorie, score=1.0, source="validation")
    if espace == "prive" and axe == AXE_THEME and categorie in {
            r["categorie"] for r in ingestion.toutes_regles()
            if r["espace"] == "prive" and r.get("sensible")}:
        d = Config.PRIVE_VERROUILLE_DIR / _slug_dossier(categorie)
    else:
        d = chemin_cible(c)
    d.mkdir(parents=True, exist_ok=True)
    if axe == AXE_PERSONNE and espace == "prive":
        _assurer_sous_dossiers_personne(Config.PRIVE_DIR / "Personnes" / _slug_dossier(nom or categorie))
    return d


def _assurer_sous_dossiers_personne(base: Path) -> None:
    """Crée les sous-dossiers standards (Identite, Banque_Fiscal, Sante, Paie)
    sous un dossier Personne de l'espace privé."""
    for sd in SOUS_DOSSIERS_PERSONNE:
        (Path(base) / sd).mkdir(parents=True, exist_ok=True)


# ============================================================================
# Analyse (sans rien déplacer)
# ============================================================================

def analyser(path, use_ia: bool = True, min_confidence: Optional[float] = None,
             min_gap: Optional[float] = None,
             hash_precalc: Optional[str] = None,
             skip_ocr: bool = False) -> Dict[str, Any]:
    """
    Analyse un document et propose un tri STRICT. Ne déplace rien, n'indexe
    rien, ne crée aucun dossier. NIVEAU 1 : espace pro/prive (mêmes seuils de
    doute) ; NIVEAU 2 : axe Projet > Personne > Thème dans l'espace retenu.
    `hash_precalc` : hash SHA-256 déjà calculé par l'appelant (évite de
    re-hasher le fichier).
    """
    path = Path(path)
    min_confidence = Config.TRI_MIN_CONFIDENCE if min_confidence is None else min_confidence
    min_gap = Config.TRI_MIN_SCORE_GAP if min_gap is None else min_gap
    seuil_sensible = Config.TRI_SENSIBLE_MIN_SCORE
    seuils = {"min_confidence": min_confidence, "min_gap": min_gap,
              "par_axe": dict(getattr(Config, "TRI_MIN_CONFIDENCE_AXE", {})),
              "sensible_min": seuil_sensible}
    # A168 : skip_ocr=True -> pas de lecture de contenu (nom de fichier seul)
    texte = "" if skip_ocr else ingestion._texte_apercu(path)
    hash_ = hash_precalc or sha256_fichier(path)
    date, date_source = date_document(texte, path)

    candidats = _candidats_regles(texte, path.name) + _candidats_entites(texte, path.name)
    candidats.sort(key=lambda c: (-c.score, PRIORITE_AXES.index(c.axe)))
    matches = [c for c in candidats if c.score > 0]

    res: Dict[str, Any] = {
        "fichier": str(path), "nom_original": path.name, "hash": hash_,
        "etat": ETAT_ATTENTE, "espace": "", "categorie": "", "sensible": False,
        "methode": "", "doute_espace": False,
        "candidat": None, "candidats": [c.to_dict() for c in matches[:5]],
        "scores": [{"axe": c.axe, "espace": c.espace, "categorie": c.categorie,
                    "cible": c.cible, "score": round(c.score, 4), "source": c.source}
                   for c in matches[:5]],
        "tags": [], "propositions": [], "chemin": None, "destination": None,
        "indexe": False, "chiffre": False, "verrouille": False,
        "deja_indexe": deja_indexe(hash_) is not None,
        "date": date, "date_source": date_source, "seuils": seuils,
        "apercu": texte[:200],
    }

    # --- Détection sensible DÉCOUPLÉE du seuil de confiance (haut rappel) ---
    sens = [c for c in matches if c.sensible]
    best_sens = max(sens, key=lambda c: c.score) if sens else None
    if best_sens and best_sens.score >= seuil_sensible:
        # Protection existante dès le sas, indépendante de MIN_CONFIDENCE
        res.update(etat=ETAT_CLASSE, candidat=best_sens.to_dict(), espace="prive",
                   categorie=best_sens.categorie, sensible=True, verrouille=True,
                   methode=(f"{best_sens.source} — protection sensible (score {best_sens.score:.2f} "
                            f">= seuil sensibilité {seuil_sensible}), indépendante du seuil de confiance"),
                   chemin=_relatif(Config.PRIVE_VERROUILLE_DIR / _slug_dossier(best_sens.categorie)))
        res["tags"] = [f"{m.axe}:{m.cible}" for m in matches if m is not best_sens][:5]
        res["propositions"] = [{"action": "classer", "chemin": res["chemin"],
                                "label": f"Protection sensible : {res['chemin']}"}]
        return res

    if not matches:
        if texte.strip():
            res["etat"] = ETAT_NOUVELLE_CATEGORIE
            res["methode"] = "aucun candidat connu"
            suggestion = _suggestion_categorie(path.name, texte) if use_ia else None
            res["categorie_proposee"] = suggestion
            res["propositions"] = [
                {"action": "nouvelle_categorie",
                 "label": f"Créer la catégorie {suggestion or '<à nommer>'} (validation requise, --espace au choix)"},
                {"action": "attente", "label": "Laisser en attente"},
                {"action": "classer",
                 "label": f"Classer dans le dossier existant {_relatif(Config.PRIVE_DIR / CATEGORIE_SECOURS)}",
                 "chemin": _relatif(Config.PRIVE_DIR / CATEGORIE_SECOURS)},
            ]
        else:
            # Règle n°6 : catégorie de secours (dossier existant "autres")
            c = Candidat(axe=AXE_THEME, espace="prive", categorie=CATEGORIE_SECOURS,
                         cible=CATEGORIE_SECOURS, score=0.0, source="secours")
            res.update(etat=ETAT_CLASSE, candidat=c.to_dict(), espace=c.espace,
                       categorie=c.categorie, methode="secours (contenu vide)",
                       chemin=_relatif(chemin_cible(c)))
            res["propositions"] = [{"action": "classer", "chemin": res["chemin"],
                                    "label": f"Classer dans le dossier existant {res['chemin']}"}]
        return res

    # --- NIVEAU 1 : espace pro vs privé, mêmes seuils de doute ---
    by_espace: Dict[str, List[Candidat]] = {}
    for m in matches:
        by_espace.setdefault(m.espace, []).append(m)
    best_par_espace = {e: max(ms, key=lambda m: m.score) for e, ms in by_espace.items()}
    if len(best_par_espace) > 1:
        vals = sorted((c.score for c in best_par_espace.values()), reverse=True)
        if vals[0] - vals[1] < min_gap:
            res["doute_espace"] = True
            res.update(etat=ETAT_A_VALIDER, candidat=matches[0].to_dict(),
                       methode=(f"doute pro/prive (meilleurs scores {vals[0]:.2f} vs {vals[1]:.2f}, "
                                f"écart < {min_gap})"))
            res["propositions"] = [
                {"action": "classer", "chemin": _relatif(chemin_cible(c)),
                 "label": f"Classer dans le dossier existant {_relatif(chemin_cible(c))} [{e}]"}
                for e, c in sorted(best_par_espace.items())]
            res["propositions"] += [
                {"action": "nouvelle_categorie", "label": "Créer la catégorie Y (validation requise)"},
                {"action": "attente", "label": "Laisser en attente"}]
            return res
    espace = next(iter(best_par_espace))
    matches = by_espace[espace]
    res["espace"] = espace

    # --- NIVEAU 2 : arbitrage Projet > Personne > Thème dans l'espace retenu ---
    c1 = matches[0]
    c2 = matches[1] if len(matches) > 1 else None
    confiance = c1.score
    ecart = confiance - c2.score if c2 else 1.0
    axe_retenu = next(a for a in PRIORITE_AXES if any(m.axe == a for m in matches))
    c_axe = max((m for m in matches if m.axe == axe_retenu), key=lambda m: m.score)
    res["tags"] = [f"{m.axe}:{m.cible}" for m in matches if m is not c_axe][:5]
    # Sous-dossier Personne piloté par la catégorie (thème) du document
    cat_theme = next((m.categorie for m in matches if m.axe == AXE_THEME), None)
    if c_axe.axe == AXE_PERSONNE and cat_theme and cat_theme != c_axe.categorie:
        c_axe = Candidat(axe=c_axe.axe, espace=c_axe.espace, categorie=cat_theme,
                         cible=c_axe.cible, score=c_axe.score,
                         sensible=c_axe.sensible, source=c_axe.source)
    # Seuil PAR AXE (calibré) ; repli sur le seuil global
    seuil = float(getattr(Config, "TRI_MIN_CONFIDENCE_AXE", {}).get(c_axe.axe, min_confidence))

    if confiance >= seuil and ecart >= min_gap:
        res.update(etat=ETAT_CLASSE, candidat=c_axe.to_dict(), categorie=c_axe.categorie,
                   sensible=False,
                   methode=f"{c_axe.source} (score {confiance:.2f} >= seuil axe {c_axe.axe} {seuil}, "
                           f"écart {ecart:.2f} >= {min_gap})",
                   chemin=_relatif(chemin_cible(c_axe)))
    else:
        res.update(etat=ETAT_A_VALIDER, candidat=c_axe.to_dict(), categorie=c_axe.categorie,
                   sensible=False,
                   methode=f"doute (confiance {confiance:.2f} < seuil {seuil} ou écart {ecart:.2f} < {min_gap})")
    res["propositions"] = _propositions(res, matches)
    return res


def _propositions(res: Dict[str, Any], matches: List[Candidat]) -> List[Dict[str, Any]]:
    """Choix proposés : 'Classer dans le dossier existant X' / 'Créer la
    catégorie Y' / 'Laisser en attente'."""
    props = []
    for c in matches[:3]:
        ch = _relatif(chemin_cible(c))
        props.append({"action": "classer", "chemin": ch,
                      "label": f"Classer dans le dossier existant {ch}"})
    if res["etat"] == ETAT_A_VALIDER:
        props.append({"action": "nouvelle_categorie",
                      "label": "Créer la catégorie Y (validation requise)"})
    props.append({"action": "attente", "label": "Laisser en attente"})
    return props


def _suggestion_categorie(nom: str, texte: str) -> Optional[str]:
    """Suggestion de nom de catégorie par l'IA LOCALE uniquement (jamais
    externe) — simple proposition, la création reste soumise à validation."""
    try:
        res = ingestion._classer_ia(nom, texte)
        return res.get("categorie") if res else None
    except Exception:
        return None


# ============================================================================
# Tri effectif (entrée tri/input) + sas attente/validation/
# ============================================================================

def trier(dossier=None, dry_run: bool = False, indexer: bool = True, use_ia: bool = True,
          chiffrer_sensibles: bool = True, crypto=None, mode_sensible: Optional[str] = None,
          collection: Optional[str] = None, delai_stabilite: Optional[float] = None,
          max_fichiers: Optional[int] = None, skip_ocr: bool = False) -> List[Dict[str, Any]]:
    """
    Tri strict de l'entrée (défaut Config.INGEST_DIR = tri/input) :
    - fichier instable (écriture en cours) -> laissé dans l'entrée, réessayé au
      prochain passage (jamais de hash prématuré) ;
    - etat "classe"  -> déplacé vers la cible (nom normalisé, collision _02,
      nom d'origine en métadonnée), indexé UNE fois (dédup SHA-256 ; vrai
      doublon = copie + référence croisée doublon_de), sensibles verrouillés
      dès le sas ;
    - sinon ("a_valider", "nouvelle_categorie") -> déplacé INTACT (nom
      d'origine) dans le sas tri/attente/validation/ avec sidecar .tri.json,
      NON indexé, aucun dossier créé.
    dry_run=True : analyse et rapporte sans rien déplacer.
    """
    dossier = Path(dossier or Config.INGEST_DIR)
    mode = mode_sensible or Config.SENSIBLE_MODE
    attente = Path(Config.TRI_ATTENTE_DIR)
    resultats: List[Dict[str, Any]] = []
    if not dossier.is_dir():
        logger.warning("Dossier d'entrée inexistant : %s", dossier)
        return resultats

    kbs: Dict[str, Any] = {}

    def _kb_pour(espace: str):
        if not indexer:
            return None
        from hermes_local.knowledge.knowledge_base import KnowledgeBase
        from hermes_local.espaces.espaces import collection_pour_espace
        col = collection or collection_pour_espace(espace)
        if col not in kbs:
            kbs[col] = KnowledgeBase(collection=col)
        return kbs[col]

    def _indexer_si_premier(res: Dict[str, Any], dest: Path) -> None:
        h = res["hash"]
        deja = deja_indexe(h)
        if deja:
            # Vrai doublon : copie conservée + référence croisée, PAS de réindexation
            res["doublon_de"] = deja.get("destination")
            logger.info("tri: sha256 %s déjà indexé — copie avec référence croisée, pas de réindexation",
                        h[:12])
            return
        kb = _kb_pour(res["espace"] or "prive")
        if kb is None:
            return
        try:
            kb.add_file(dest, metadata={"espace": res["espace"], "categorie": res["categorie"],
                                        "sensible": res["sensible"], "sha256": h,
                                        "nom_original": res.get("nom_original"),
                                        "date_source": res.get("date_source"),
                                        "tags": res.get("tags", []),
                                        "axe": (res.get("candidat") or {}).get("axe", "")})
            marquer_indexe(h, dest, {"categorie": res["categorie"], "espace": res["espace"],
                                     "nom_original": res.get("nom_original"),
                                     "date_source": res.get("date_source")})
            res["indexe"] = True
        except Exception as e:
            logger.info("Indexation KB (sha256 %s) : %s", h[:12], e)
            res["erreur"] = f"indexation : {e}"

    lock = _acquerir_run_lock()
    check_every = max(1, int(getattr(Config, "TRI_RAM_CHECK_EVERY", 25)))
    garde_fou = float(getattr(Config, "TRI_RAM_GARDEFOU_GO", 2.0))
    traites = 0
    for n, f in enumerate(sorted(dossier.iterdir())):
        if not f.is_file() or f.name.startswith("."):
            continue
        # A167 : --max N -> on s'arrête proprement après N fichiers traités
        if max_fichiers is not None and traites >= max_fichiers:
            logger.info("tri: --max %d atteint — arrêt propre (reprise au prochain run)", max_fichiers)
            break
        # HERMES_TRI_SKIP_IMAGES=1 : les photos restent dans l'entrée, non
        # traitées (le tri des photos — lieux, personnes… — est un chantier
        # séparé). Aucun hash, aucune décision, aucun déplacement.
        if getattr(Config, "TRI_SKIP_IMAGES", False) and f.suffix.lower() in getattr(Config, "TRI_IMAGE_SKIP_SUFFIXES", set()):
            continue
        # Garde-fou RAM (anti exit 137/OOM) : si la RAM libre passe sous le
        # seuil, on attend un peu que ça se libère, puis on s'arrête PROPREMENT
        # — le fichier courant reste dans l'entrée, repris au prochain run.
        if n and n % check_every == 0:
            libre = _ram_libre_go()
            if libre is not None and libre < garde_fou:
                logger.warning("tri: RAM libre %.1f Go < garde-fou %.1f Go — attente de libération",
                               libre, garde_fou)
                for _ in range(12):
                    time.sleep(5)
                    libre = _ram_libre_go()
                    if libre is None or libre >= garde_fou:
                        break
                if libre is not None and libre < garde_fou:
                    logger.error("tri: RAM libre toujours %.1f Go — arrêt propre "
                                 "(reprise au prochain run)", libre)
                    flush_index()
                    _liberer_run_lock(lock)
                    return resultats
        if not fichier_stable(f, delai_stabilite):
            # Hash prématuré évité : on ne touche à rien, réessai au prochain run
            res = {"fichier": str(f), "nom_original": f.name, "etat": ETAT_ATTENTE,
                   "methode": "fichier instable (écriture en cours) — laissé dans l'entrée",
                   "destination": None, "indexe": False, "hash": None}
            resultats.append(res)
            _journaliser(res)
            continue
        h = sha256_fichier(f)
        deja = deja_indexe(h)
        if deja and dry_run:
            # dry-run : on rapporte le doublon sans RIEN déplacer ni journaliser
            resultats.append({"fichier": str(f), "nom_original": f.name, "hash": h,
                              "etat": ETAT_CLASSE, "espace": deja.get("espace", ""),
                              "categorie": deja.get("categorie", ""), "sensible": False,
                              "methode": "doublon SHA-256 connu (dry-run : rien déplacé)",
                              "destination": None, "indexe": False, "deja_indexe": True,
                              "doublon_de": deja.get("destination")})
            continue
        if deja:
            # Doublon connu : PAS d'extraction ni d'embedding — copie directe
            # à côté du premier exemplaire (même contenu = même dossier).
            dest_dir = (Path(deja["destination"]).parent
                        if deja.get("destination") else Config.PRIVE_DIR / CATEGORIE_SECOURS)
            dest_dir.mkdir(parents=True, exist_ok=True)
            nom = nom_fichier_normalise(f, "", deja.get("categorie") or CATEGORIE_SECOURS)
            dest = assert_within(Config.BASE_DIR, _eviter_collision(dest_dir / nom), what="destination de tri")  # C183
            shutil.move(str(f), str(dest))
            marquer_indexe(h, dest)  # référence croisée, pas de réindexation
            res = {"fichier": str(f), "nom_original": f.name, "hash": h,
                   "etat": ETAT_CLASSE, "espace": deja.get("espace", ""),
                   "categorie": deja.get("categorie", ""), "sensible": False,
                   "methode": "doublon SHA-256 connu — copié à côté du premier exemplaire, sans réanalyse",
                   "destination": str(dest), "indexe": False, "deja_indexe": True,
                   "doublon_de": deja.get("destination"),
                   "chiffre": False, "verrouille": False,
                   "date": None, "date_source": "ingestion"}
            _journaliser(res)
            resultats.append(res)
            continue
        try:
            res = analyser(f, use_ia=use_ia, hash_precalc=h, skip_ocr=skip_ocr)
        except Exception as e:
            resultats.append({"fichier": str(f), "etat": "erreur", "erreur": str(e),
                              "destination": None, "indexe": False})
            continue
        res["fichier"] = str(f)
        res["nom_original"] = f.name
        traites += 1  # A167 : compte les fichiers effectivement traités
        _log_scores(res)

        if dry_run:
            resultats.append(res)
            continue

        if res["etat"] == ETAT_CLASSE:
            c = res["candidat"]
            if res["sensible"]:
                dest_dir = Config.PRIVE_VERROUILLE_DIR / _slug_dossier(res["categorie"])
                from hermes_local.espaces.espaces import verrouiller_dossier
                verrouiller_dossier(Config.PRIVE_VERROUILLE_DIR)
                verrouiller_dossier(dest_dir)
            else:
                dest_dir = chemin_cible(Candidat(**{k: c[k] for k in
                                                    ("axe", "espace", "categorie", "cible", "score", "sensible", "source")}))
            dest_dir.mkdir(parents=True, exist_ok=True)
            emetteur = c.get("cible", "") if c and c.get("axe") in (AXE_PROJET, AXE_PERSONNE) else ""
            nom = nom_fichier_normalise(f, res.get("apercu", ""), res["categorie"],
                                        emetteur=emetteur, date=res.get("date"))
            dest = assert_within(Config.BASE_DIR, _eviter_collision(dest_dir / nom), what="destination de tri")  # C183
            if res["sensible"] and mode == "fichier" and chiffrer_sensibles:
                try:
                    from hermes_local.securite.crypto import LocalCrypto
                    cr = crypto or LocalCrypto()
                    enc = cr.encrypt_file(f, dst=dest.with_name(dest.name + ".enc"))
                    f.unlink()
                    res["destination"] = str(enc)
                    res["chiffre"] = True
                except Exception as e:
                    res["erreur"] = f"chiffrement : {e}"
                    shutil.move(str(f), str(dest))
                    res["destination"] = str(dest)
            else:
                shutil.move(str(f), str(dest))
                res["destination"] = str(dest)
                res["verrouille"] = res["sensible"]
                if (not res["sensible"] and c and c.get("axe") == AXE_PERSONNE
                        and c.get("espace") == "prive"):
                    _assurer_sous_dossiers_personne(
                        Config.PRIVE_DIR / "Personnes" / _slug_dossier(c.get("cible") or ""))
                _indexer_si_premier(res, dest)
                if res.get("deja_indexe"):
                    marquer_indexe(res["hash"], dest)  # doublon : référence croisée
        else:
            # Sas attente/validation/ : déplacé INTACT (nom d'origine) + sidecar,
            # NON indexé, aucun dossier créé. Log au hash uniquement (jamais de
            # nom de fichier ni de contenu en clair dans les logs).
            from hermes_local.espaces.espaces import verrouiller_dossier
            verrouiller_dossier(attente)
            dest = assert_within(Config.BASE_DIR, _eviter_collision(attente / f.name), what="sas attente")  # C183
            shutil.move(str(f), str(dest))
            res["destination"] = str(dest)
            sidecar = attente / (dest.name + ".tri.json")
            meta = {k: v for k, v in res.items() if k not in ("apercu",)}
            meta["ts"] = datetime.now().isoformat(timespec="seconds")
            sidecar.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
            logger.info("tri: sha256 %s -> sas attente/validation (etat=%s) — en attente de validation",
                        res["hash"][:12], res["etat"])
        _journaliser(res)
        resultats.append(res)
    flush_index()
    _liberer_run_lock(lock)
    return resultats


# ============================================================================
# Sas : liste "à valider" (avec le POURQUOI + TTL) + validation explicite
# ============================================================================

def lister_attente(ttl_jours: Optional[int] = None) -> List[Dict[str, Any]]:
    """Liste les documents du sas (sidecars .tri.json) avec le pourquoi du
    doute (candidats + scores) et l'alerte TTL (TRI_ATTENTE_TTL_JOURS)."""
    attente = Path(Config.TRI_ATTENTE_DIR)
    ttl = Config.TRI_ATTENTE_TTL_JOURS if ttl_jours is None else ttl_jours
    out = []
    if not attente.is_dir():
        return out
    maintenant = datetime.now()
    for sc in sorted(attente.glob("*.tri.json")):
        try:
            meta = json.loads(sc.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            continue
        f = sc.with_name(sc.name[:-len(".tri.json")])
        ts = meta.get("ts") or ""
        age_j = None
        alerte = False
        if ts:
            try:
                age_j = (maintenant - datetime.fromisoformat(ts)).days
                alerte = age_j > ttl
            except ValueError:
                pass
        out.append({**meta,
                    "fichier": str(f) if f.exists() else sc.name[:-len(".tri.json")],
                    "existe": f.exists(), "age_jours": age_j, "ttl_jours": ttl,
                    "alerte_ttl": alerte})
    return out


def purger_attente(ttl_jours: Optional[int] = None, dry_run: bool = False) -> List[Dict[str, Any]]:
    """Cycle de vie du sas : déplace les documents expirés (age > TTL) vers la
    catégorie de secours espace_prive/autres/ — JAMAIS de suppression, chaque
    déplacement est journalisé."""
    ttl = Config.TRI_ATTENTE_TTL_JOURS if ttl_jours is None else ttl_jours
    secours = Config.PRIVE_DIR / CATEGORIE_SECOURS
    out = []
    for entry in lister_attente(ttl_jours=ttl):
        if not entry.get("alerte_ttl") or not entry.get("existe"):
            continue
        f = Path(entry["fichier"])
        res = {"fichier": str(f), "nom_original": f.name, "hash": entry.get("hash"),
               "etat": ETAT_CLASSE, "categorie": CATEGORIE_SECOURS, "espace": "prive",
               "methode": f"purge sas : TTL {ttl} j dépassé (âge {entry.get('age_jours')} j) -> secours",
               "destination": None, "indexe": False, "seuils": _seuils(),
               "scores": entry.get("scores", []), "candidat": entry.get("candidat")}
        if not dry_run:
            secours.mkdir(parents=True, exist_ok=True)
            dest = assert_within(Config.BASE_DIR, _eviter_collision(secours / f.name), what="secours")  # C183
            shutil.move(str(f), str(dest))
            res["destination"] = str(dest)
            (Path(Config.TRI_ATTENTE_DIR) / (f.name + ".tri.json")).unlink(missing_ok=True)
            _journaliser(res, valide_par="purge sas (TTL)")
        out.append(res)
    flush_index()
    return out


def _lire_sidecar(f: Path) -> Dict[str, Any]:
    sc = f.with_name(f.name + ".tri.json")
    if sc.is_file():
        try:
            return json.loads(sc.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


def valider(fichier, action: str, dans: Optional[str] = None, categorie: Optional[str] = None,
            espace: Optional[str] = None, axe: Optional[str] = None, nom: Optional[str] = None,
            indexer: bool = True, chiffrer_sensibles: bool = True, crypto=None,
            mode_sensible: Optional[str] = None, collection: Optional[str] = None) -> Dict[str, Any]:
    """
    Validation explicite d'un document du sas (seul point d'entrée pour créer
    un dossier / déplacer / indexer) :
      - action "dans"      : 'Classer dans le dossier existant X' — le dossier
                             DOIT exister (sous BASE_DIR), sinon refus et le
                             document reste en attente ;
      - action "categorie" : 'Créer la catégorie Y' — création explicite ;
      - action "attente"   : 'Laisser en attente' — reste dans le sas.
    Le fichier du sas était intact ; le renommage normalisé
    (AAAA-MM-JJ_Categorie_Emetteur.ext) n'a lieu QU'ICI, au placement final.
    Dédup SHA-256 : indexation exactement une seule fois.
    """
    attente = Path(Config.TRI_ATTENTE_DIR)
    f = Path(fichier)
    if not f.is_absolute():
        f = attente / f.name
    if not f.is_file():
        raise FileNotFoundError(f"Document du sas introuvable : {f}")
    meta = _lire_sidecar(f)
    mode = mode_sensible or Config.SENSIBLE_MODE
    res: Dict[str, Any] = {"fichier": str(f), "nom_original": f.name, "action": action,
                           "etat": ETAT_ATTENTE, "destination": None, "indexe": False,
                           "erreur": None, "hash": sha256_fichier(f),
                           "date": meta.get("date"), "date_source": meta.get("date_source"),
                           "seuils": meta.get("seuils") or _seuils(),
                           "scores": meta.get("scores", []), "candidat": meta.get("candidat")}

    if action == "attente":
        meta["etat"] = ETAT_ATTENTE
        (attente / (f.name + ".tri.json")).write_text(
            json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
        res["etat"] = ETAT_ATTENTE
        _journaliser(res, valide_par="cli tri valider --attente")
        return res

    if action == "dans":
        if not dans:
            raise ValueError("action 'dans' : indiquez --dans <chemin relatif sous BASE_DIR>")
        cible = (Config.BASE_DIR / dans).resolve()
        base = Config.BASE_DIR.resolve()
        if base not in cible.parents and cible != base:
            raise ValueError(f"chemin hors de {base} refusé : {dans}")
        if not cible.is_dir():
            raise ValueError(f"dossier non confirmé (inexistant) : {dans} — aucune écriture, "
                             "document laissé en attente ; créez-le d'abord (tri categorie add)")
        dest_dir = cible
        res["categorie"] = meta.get("categorie", "")
        res["espace"] = meta.get("espace", "")
    elif action == "categorie":
        if not categorie:
            raise ValueError("action 'categorie' : indiquez --categorie <nom>")
        espace = espace or meta.get("espace") or "prive"
        axe = axe or AXE_THEME
        dest_dir = creer_categorie(espace, categorie, axe=axe, nom=nom or "")
        res["categorie"] = categorie
        res["espace"] = espace
        res["axe"] = axe
    else:
        raise ValueError(f"action inconnue : {action} (dans|categorie|attente)")

    # Catégorie sensible : on garde la protection existante (verrouille/ ou .enc)
    sensible = bool(meta.get("sensible"))
    if sensible and mode != "fichier":
        dest_dir = Config.PRIVE_VERROUILLE_DIR / _slug_dossier(res.get("categorie") or meta.get("categorie", ""))
        from hermes_local.espaces.espaces import verrouiller_dossier
        verrouiller_dossier(Config.PRIVE_VERROUILLE_DIR)
        verrouiller_dossier(dest_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    h = res["hash"]
    cmeta = meta.get("candidat") if isinstance(meta.get("candidat"), dict) else {}
    axe_final = axe or cmeta.get("axe") or AXE_THEME
    emetteur = (nom or cmeta.get("cible", "")) if axe_final in (AXE_PERSONNE, AXE_PROJET) else ""
    nom_cible = nom_fichier_normalise(f, "", res.get("categorie") or meta.get("categorie", ""),
                                      emetteur=emetteur, date=meta.get("date"))
    dest = assert_within(Config.BASE_DIR, _eviter_collision(dest_dir / nom_cible), what="validation")  # C183

    if sensible and mode == "fichier" and chiffrer_sensibles:
        from hermes_local.securite.crypto import LocalCrypto
        cr = crypto or LocalCrypto()
        enc = cr.encrypt_file(f, dst=dest.with_name(dest.name + ".enc"))
        f.unlink()
        res.update(destination=str(enc), chiffre=True, etat=ETAT_CLASSE)
    else:
        shutil.move(str(f), str(dest))
        res.update(destination=str(dest), etat=ETAT_CLASSE, verrouille=sensible)

    deja = deja_indexe(h)
    if deja:
        res["doublon_de"] = deja.get("destination")  # référence croisée, pas de réindexation
    if indexer and not deja:
        from hermes_local.knowledge.knowledge_base import KnowledgeBase
        from hermes_local.espaces.espaces import collection_pour_espace
        col = collection or collection_pour_espace(res.get("espace") or "prive")
        try:
            KnowledgeBase(collection=col).add_file(
                dest, metadata={"espace": res.get("espace"), "categorie": res.get("categorie"),
                                "sensible": sensible, "sha256": h, "nom_original": f.name,
                                "date_source": res.get("date_source"),
                                "tags": meta.get("tags", []), "valide_par": "cli tri valider"})
            marquer_indexe(h, dest, {"categorie": res.get("categorie"), "espace": res.get("espace"),
                                     "nom_original": f.name, "date_source": res.get("date_source")})
            res["indexe"] = True
        except Exception as e:
            res["erreur"] = f"indexation : {e}"
    res["deja_indexe"] = bool(deja)
    marquer_indexe(h, dest)  # registre persistant : destinations += dest
    flush_index()
    (attente / (f.name + ".tri.json")).unlink(missing_ok=True)
    _journaliser(res, valide_par=f"cli tri valider --{action}")
    return res


# ============================================================================
# Boucle de retour : reclassification manuelle d'un document déjà classé
# ============================================================================

def reclasser(fichier, dans: str, categorie: Optional[str] = None, espace: Optional[str] = None,
              mots: Optional[List[str]] = None, indexer: bool = False) -> Dict[str, Any]:
    """Reclasse un document DÉJÀ classé vers un dossier EXISTANT (boucle de
    retour) : déplacement + mise à jour du registre SHA-256 + journal. Si
    `mots` + `categorie` + `espace` sont fournis, alimente aussi les règles
    perso (regles_classement.json) — jamais automatiquement depuis un nom."""
    f = Path(fichier)
    if not f.is_absolute():
        f = Config.BASE_DIR / f
    f = f.resolve()
    base = Config.BASE_DIR.resolve()
    if base not in f.parents:
        raise ValueError(f"fichier hors de {base} refusé : {f}")
    if str(Config.INGEST_DIR) in str(f) or str(Config.TRI_ATTENTE_DIR) in str(f):
        raise ValueError("reclasser s'applique à un document déjà classé, pas à l'entrée ni au sas")
    if not f.is_file():
        raise FileNotFoundError(f"Fichier introuvable : {f}")
    cible = (base / dans).resolve()
    if base not in cible.parents and cible != base:
        raise ValueError(f"chemin hors de {base} refusé : {dans}")
    if not cible.is_dir():
        raise ValueError(f"dossier non confirmé (inexistant) : {dans}")
    h = sha256_fichier(f)
    dest = assert_within(Config.BASE_DIR, _eviter_collision(cible / f.name), what="reclassement")  # C183 : nom courant conservé
    res: Dict[str, Any] = {"fichier": str(f), "nom_original": f.name, "hash": h,
                           "etat": ETAT_CLASSE, "destination": None, "indexe": False,
                           "methode": f"reclassement manuel -> {dans}", "seuils": _seuils()}
    shutil.move(str(f), str(dest))
    res["destination"] = str(dest)
    avant = deja_indexe(h)
    res["reclasse_de"] = avant.get("destination") if avant else None
    marquer_indexe(h, dest, {"reclasse_de": res["reclasse_de"]})
    if indexer:
        from hermes_local.knowledge.knowledge_base import KnowledgeBase
        from hermes_local.espaces.espaces import collection_pour_espace
        try:
            KnowledgeBase(collection=collection_pour_espace("prive")).add_file(
                dest, metadata={"sha256": h, "nom_original": f.name,
                                "reclasse_de": res["reclasse_de"], "valide_par": "cli tri reclasser"})
            res["indexe"] = True
        except Exception as e:
            res["erreur"] = f"indexation : {e}"
    if mots and categorie and espace:
        _ajouter_regle_perso(espace, categorie, mots)
        res["regle_ajoutee"] = {"espace": espace, "categorie": categorie, "mots": list(mots)}
    flush_index()
    _journaliser(res, valide_par="cli tri reclasser")
    return res


def lister_regles() -> List[Dict[str, Any]]:
    """A176 : règles perso (regles_classement.json), telles quelles."""
    return ingestion.charger_regles_utilisateur()


def exporter_regles(path) -> int:
    """A176 : exporte les règles perso en JSON. Retourne le nb de règles."""
    regles = lister_regles()
    Path(path).write_text(json.dumps(regles, indent=2, ensure_ascii=False), encoding="utf-8")
    return len(regles)


def importer_regles(path) -> int:
    """A176 : importe des règles perso depuis un JSON (liste de {espace, categorie, mots})."""
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    if not isinstance(data, list):
        raise ValueError("Le fichier doit contenir une liste JSON de règles")
    p = Path(Config.BASE_DIR) / ingestion.FICHIER_REGLES_UTILISATEUR
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return len(data)


def renommer_categorie(espace: str, ancien: str, nouveau: str) -> Path:
    """A174 : renomme une catégorie (dossier déplacé + règles perso mises à jour)."""
    base = Config.PRO_DOCS_DIR if espace == "pro" else Config.PRIVE_DIR
    src = assert_within(base, _chemin_categorie(base, ancien), what="catégorie source")  # C183
    dst = assert_within(base, _chemin_categorie(base, nouveau), what="catégorie cible")  # C183
    if src.exists():
        if dst.exists():
            raise ValueError(f"La catégorie cible existe déjà : {dst}")
        shutil.move(str(src), str(dst))
    # met à jour les règles perso pointant sur l'ancienne catégorie
    regles = lister_regles()
    for r in regles:
        if r.get("espace") == espace and r.get("categorie") == ancien:
            r["categorie"] = nouveau
    p = Path(Config.BASE_DIR) / ingestion.FICHIER_REGLES_UTILISATEUR
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(regles, indent=2, ensure_ascii=False), encoding="utf-8")
    return dst


def suggestions_regles(min_score: float = 0.5, top: int = 10) -> List[Dict[str, Any]]:
    """A178 : candidats récurrents dans le sas d'attente -> suggestions de règles perso."""
    import collections
    compteur: Dict[tuple, list] = collections.defaultdict(list)
    for r in lister_attente():
        for c in r.get("candidats", []):
            if (c.get("score") or 0) >= min_score:
                cle = (c.get("espace", "?"), c.get("categorie", "?"), c.get("cible", ""))
                compteur[cle].append(c.get("score"))
    out = [{"espace": k[0], "categorie": k[1], "cible": k[2],
            "nb": len(v), "score_moyen": round(sum(v) / len(v), 3)}
           for k, v in compteur.items()]
    out.sort(key=lambda x: (-x["nb"], -x["score_moyen"]))
    return out[:top]


def _ajouter_regle_perso(espace: str, categorie: str, mots: List[str]) -> None:
    """Alimente regles_classement.json (règles perso, prioritaires) avec les
    mots-clés fournis EXPLICITEMENT lors d'un reclassement manuel."""
    p = Path(Config.BASE_DIR) / ingestion.FICHIER_REGLES_UTILISATEUR
    regles = ingestion.charger_regles_utilisateur()
    regles = [r for r in regles
              if not (r["espace"] == espace and r["categorie"] == categorie)]
    regles.insert(0, {"espace": espace, "categorie": categorie,
                       "sensible": False, "mots": [m.lower() for m in mots]})
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(regles, indent=2, ensure_ascii=False), encoding="utf-8")
