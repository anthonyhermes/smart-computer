"""
Scan de l'ordinateur : découverte des fichiers intéressants (Hermes Local).

`cli.py scan` parcourt des racines (par défaut le dossier utilisateur) en
LECTURE SEULE — aucun fichier n'est déplacé, modifié, supprimé ni ouvert
(sauf --contenu) — et repère tout ce qui peut alimenter la base de
données (KB) ou le suivi perso :

- usage "kb"     : documents indexables dans la base de connaissances
                   (pdf, docx, pptx, txt, md, html, csv, eml, ics, json),
                   avec indication des fichiers DÉJÀ indexés dans la KB
                   (collections hermes_kb_pro / hermes_kb_prive)
- usage "suivi"  : fichiers de suivi perso repérés par leur NOM
                   (todo, notes, journal, agenda, budget, courses, idées...)
- usage "chiffre": fichiers déjà chiffrés (.enc) — listés, jamais lus

Chaque fichier est classé (espace pro/prive, catégorie, sensible) par son
nom via les mêmes règles que l'ingestion (REGLES + regles perso) ; avec
`contenu=True` (`--contenu`), le texte est aussi extrait (comme `classer
--no-ia`) pour classer par le contenu.

Exclusions par défaut : dossiers/fichiers cachés (préfixe "."), .git,
node_modules, venvs, AppData, Program Files, Windows, corbeille, et
Config.BASE_DIR (~/.hermes_local, déjà organisé par ailleurs).

Le catalogue du dernier scan est persisté dans Config.SCAN_FILE
(~/.hermes_local/scan/scan.json) : `nouveaux=True` (`--nouveaux`) ne
rapporte que les fichiers apparus ou modifiés depuis le scan précédent.

Sur choix explicite (`--copier-inbox`), les fichiers trouvés peuvent être
COPIÉS (shutil.copy2) vers l'inbox (Config.INGEST_DIR) pour un futur
`ingest` — JAMAIS déplacés ni supprimés : la source (y compris sur une clé
USB ou un disque externe) reste intacte.

Compatibilité : Python 3.12+, bibliothèque standard uniquement.
"""

import json
import logging
import os
import re
import shutil
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

# Extensions considérées comme indexables dans la KB (extract_text_from_file)
EXTENSIONS_KB: Set[str] = {
    ".pdf", ".docx", ".pptx", ".txt", ".md", ".html", ".htm",
    ".csv", ".eml", ".ics", ".json",
}

# Mots (racines de 5 caractères, comme ingestion) repérant un fichier de suivi perso
MOTS_SUIVI = [
    "todo", "tache", "liste", "note", "journal", "agenda", "rappel",
    "idee", "habitude", "budget", "courses", "suivi", "objectif",
    "projet", "reunion", "compte-rendu",
]

# Dossiers exclus par défaut (noms en minuscules) + tout dossier/fichier caché (".")
DOSSIERS_EXCLUS: Set[str] = {
    ".git", ".hg", ".svn", "node_modules", "__pycache__",
    ".venv", "venv", "env", "appdata", "local settings",
    "program files", "program files (x86)", "windows",
    "$recycle.bin", "system volume information", "recycler", "msocache",
}

PROFONDEUR_DEFAUT = 8
TAILLE_MAX_MO_DEFAUT = 50.0


def _norm(p) -> str:
    """Chemin normalisé pour comparaisons (insensible à la casse sous Windows)."""
    return os.path.normcase(os.path.abspath(str(p)))


def _stems(texte: str) -> set:
    return {t[:5] for t in re.findall(r"\w+", (texte or "").lower()) if len(t) > 2}


def _est_suivi(nom: str) -> bool:
    tiges = _stems(nom)
    return any(t.startswith(mot[:5]) for mot in MOTS_SUIVI for t in tiges)


def _classer_nom(nom: str) -> Dict[str, Any]:
    """Classe un fichier par son NOM uniquement, via les règles d'ingestion."""
    from hermes_local.knowledge.ingestion import toutes_regles
    fichier = _stems(nom)
    best = None
    for regle in toutes_regles():
        s = sum(1 for mot in regle["mots"] if any(t.startswith(mot[:5]) for t in fichier))
        if s > 0 and (best is None or s > best[0]):
            best = (s, regle)
    if best:
        s, regle = best
        return {"espace": regle["espace"], "categorie": regle["categorie"],
                "sensible": regle["sensible"],
                "methode": f"mots-cles (nom, score {s})"}
    return {"espace": "prive", "categorie": "autres", "sensible": False,
            "methode": "defaut (aucun mot-cle)"}


def _classer_contenu(path: Path) -> Dict[str, Any]:
    """Classe un fichier par son CONTENU extrait (comme `classer --no-ia`, sans appel IA)."""
    from hermes_local.knowledge.ingestion import classer_fichier
    cls = classer_fichier(path, use_ia=False)
    return {"espace": cls["espace"], "categorie": cls["categorie"],
            "sensible": cls["sensible"], "methode": cls["methode"]}


def _sources_kb() -> Set[str]:
    """Chemins (normalisés) déjà indexés dans les collections KB pro/privé."""
    from hermes_local.espaces.espaces import collection_pour_espace
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    sources: Set[str] = set()
    for espace in ("pro", "prive"):
        try:
            kb = KnowledgeBase(collection=collection_pour_espace(espace))
            sources.update(_norm(d.get("source", "")) for d in kb.list_documents())
        except Exception as e:
            logger.warning("Lecture KB (%s) impossible : %s", espace, e)
    return sources


@dataclass
class ResultatScan:
    date: str
    racines: List[str]
    nb_parcourus: int = 0
    fichiers: List[Dict[str, Any]] = field(default_factory=list)
    erreurs: List[str] = field(default_factory=list)
    kb_verifiee: bool = False
    usage: str = "tous"

    def to_dict(self) -> Dict[str, Any]:
        return {
            "date": self.date,
            "racines": self.racines,
            "nb_parcourus": self.nb_parcourus,
            "nb_trouves": len(self.fichiers),
            "usage": self.usage,
            "kb_verifiee": self.kb_verifiee,
            "fichiers": self.fichiers,
            "erreurs": self.erreurs,
        }


def charger_catalog(path=None) -> Dict[str, Any]:
    """Catalogue du scan précédent (Config.SCAN_FILE) ; dict vide si absent/invalide."""
    p = Path(path) if path else Path(Config.SCAN_FILE)
    if not p.is_file():
        return {}
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError) as e:
        logger.warning("Catalogue de scan illisible (%s) : %s", p, e)
        return {}


def sauvegarder_catalog(resultat: ResultatScan, path=None) -> Path:
    """
    Persiste le catalogue (date + fichiers avec mtime/taille, clés normalisées)
    pour --nouveaux. Fusionne avec le catalogue existant : un scan filtré
    (ex: --nouveaux) ne fait pas perdre les entrées précédentes.
    """
    p = Path(path) if path else Path(Config.SCAN_FILE)
    p.parent.mkdir(parents=True, exist_ok=True)
    existant = charger_catalog(p).get("fichiers", {})
    fichiers = dict(existant) if isinstance(existant, dict) else {}
    for f in resultat.fichiers:
        fichiers[_norm(f["chemin"])] = {"mtime": f["mtime"], "taille": f["taille"]}
    catalog = {"date": resultat.date, "racines": resultat.racines, "fichiers": fichiers}
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(catalog, indent=2, ensure_ascii=False), encoding="utf-8")
    os.replace(tmp, p)
    return p


def scanner(racines: Optional[List[Any]] = None,
            profondeur: int = PROFONDEUR_DEFAUT,
            taille_max_mo: float = TAILLE_MAX_MO_DEFAUT,
            extensions: Optional[Set[str]] = None,
            contenu: bool = False,
            usage: str = "tous",
            nouveaux: bool = False,
            verifier_kb: bool = True,
            hash_only: bool = False,
            resume: bool = False) -> ResultatScan:
    """
    Scanne les racines (défaut : dossier utilisateur) en lecture seule.

    extensions : restreint aux suffixes donnés (ex: {".pdf", ".md"}).
    contenu    : extrait le texte des fichiers pour classer par le contenu.
    usage      : filtre "tous" | "kb" | "suivi" | "chiffre".
    nouveaux   : ne garde que les fichiers absents du catalogue précédent ou modifiés.
    verifier_kb: marque "deja_indexe" selon les collections KB pro/privé.
    hash_only (A180) : scan rapide — sha256 seul, sans classement ni contenu.
    resume (A181) : ignore les fichiers déjà faits du run précédent (état persistant).
    """
    if racines:
        liste_racines = [Path(r) for r in racines]
    else:
        liste_racines = [Path.home()]
    taille_max = int(taille_max_mo * 1024 * 1024)
    precedent = charger_catalog() if nouveaux else {}
    deja_vus = {k: v for k, v in precedent.get("fichiers", {}).items()
                if isinstance(v, dict)}
    # A181 : état de reprise (chemins déjà traités au run précédent)
    etat_path = Path(Config.BASE_DIR) / "scan_state.json"
    faits = set()
    if resume and etat_path.exists():
        try:
            faits = set(json.loads(etat_path.read_text(encoding="utf-8")).get("faits", []))
        except Exception:
            faits = set()
    sources_kb = _sources_kb() if verifier_kb else set()
    base_norm = _norm(Config.BASE_DIR)

    res = ResultatScan(date=datetime.now().isoformat(timespec="seconds"),
                       racines=[str(r) for r in liste_racines], usage=usage,
                       kb_verifiee=verifier_kb)

    for racine in liste_racines:
        if not racine.is_dir():
            res.erreurs.append(f"racine inexistante : {racine}")
            continue
        for dirpath, dirnames, filenames in os.walk(racine, followlinks=False):
            dp_norm = _norm(dirpath)
            if dp_norm == base_norm or dp_norm.startswith(base_norm + os.sep):
                dirnames[:] = []  # ~/.hermes_local est déjà organisé : on n'y entre pas
                continue
            rel = Path(dirpath).relative_to(racine)
            profondeur_courante = len(rel.parts)
            dirnames[:] = sorted(
                d for d in dirnames
                if not d.startswith(".") and d.lower() not in DOSSIERS_EXCLUS
            )
            if profondeur_courante >= profondeur:
                dirnames[:] = []
            for fn in sorted(filenames):
                if fn.startswith("."):
                    continue
                p = Path(dirpath) / fn
                res.nb_parcourus += 1
                try:
                    st = p.stat()
                except OSError as e:
                    res.erreurs.append(f"{p} : {e}")
                    continue
                if profondeur_courante > profondeur:
                    continue
                if st.st_size > taille_max:
                    continue
                suffix = p.suffix.lower()
                if suffix == ".enc":
                    usages = ["chiffre"]
                else:
                    usages = []
                    if suffix in EXTENSIONS_KB:
                        usages.append("kb")
                    if _est_suivi(fn):
                        usages.append("suivi")
                    if not usages:
                        continue
                if extensions and suffix not in extensions:
                    continue
                if usage != "tous" and usage not in usages:
                    continue
                if resume and _norm(p) in faits:
                    continue  # A181 : déjà fait au run précédent
                mtime = datetime.fromtimestamp(st.st_mtime).isoformat(timespec="seconds")
                prec = deja_vus.get(_norm(p))
                est_nouveau = prec is None or prec.get("mtime") != mtime or prec.get("taille") != st.st_size
                if nouveaux and not est_nouveau:
                    continue
                try:
                    if hash_only and suffix != ".enc":
                        # A180 : hash seul, pas de classement
                        import hashlib as _hl
                        h = _hl.sha256()
                        with open(p, "rb") as fh:
                            for chunk in iter(lambda: fh.read(1 << 20), b""):
                                h.update(chunk)
                        cls = {"espace": "?", "categorie": "hash", "sensible": False,
                               "methode": f"hash-only {h.hexdigest()[:12]}"}
                    elif contenu and suffix != ".enc":
                        cls = _classer_contenu(p)
                    else:
                        cls = _classer_nom(fn)
                except Exception as e:
                    logger.info("Classement impossible pour %s (%s)", p, e)
                    cls = {"espace": "?", "categorie": "erreur", "sensible": False,
                           "methode": f"erreur ({e})"}
                res.fichiers.append({
                    "chemin": str(p),
                    "nom": fn,
                    "extension": suffix,
                    "taille": st.st_size,
                    "mtime": mtime,
                    "usages": usages,
                    "espace": cls["espace"],
                    "categorie": cls["categorie"],
                    "sensible": cls["sensible"],
                    "methode": cls["methode"],
                    "deja_indexe": _norm(p) in sources_kb if sources_kb else False,
                    "nouveau": est_nouveau,
                })
    res.fichiers.sort(key=lambda f: ("kb" not in f["usages"], f["espace"], f["chemin"]))
    if resume:
        # A181 : persiste les chemins traités pour reprendre au prochain run
        try:
            etat_path.parent.mkdir(parents=True, exist_ok=True)
            etat_path.write_text(json.dumps({
                "date": res.date, "faits": sorted(faits | {_norm(Path(f["chemin"])) for f in res.fichiers})
            }, ensure_ascii=False), encoding="utf-8")
        except OSError:
            pass
    return res


def copier_vers_inbox(fichiers: List[Dict[str, Any]], dossier_inbox=None) -> Dict[str, Any]:
    """
    COPIE (shutil.copy2 — jamais de déplacement ni de suppression de la source)
    les fichiers trouvés vers l'inbox (Config.INGEST_DIR) pour un futur `ingest`.

    Les fichiers .enc sont ignorés (déjà chiffrés au repos). Un fichier déjà
    présent dans l'inbox (même taille + même mtime) n'est pas recopié ; en cas
    de collision de nom, un suffixe __1, __2... est ajouté.
    """
    dest_dir = Path(dossier_inbox or Config.INGEST_DIR)
    dest_dir.mkdir(parents=True, exist_ok=True)
    copies: List[Dict[str, str]] = []
    ignores: List[tuple] = []
    erreurs: List[str] = []
    for f in fichiers:
        src = Path(f["chemin"])
        if f.get("extension") == ".enc":
            ignores.append((str(src), "déjà chiffré (.enc) : non copié vers l'inbox"))
            continue
        if not src.is_file():
            erreurs.append(f"{src} : introuvable")
            continue
        try:
            st = src.stat()
        except OSError as e:
            erreurs.append(f"{src} : {e}")
            continue
        dest = dest_dir / src.name
        if dest.exists():
            try:
                if dest.stat().st_size == st.st_size and dest.stat().st_mtime == st.st_mtime:
                    ignores.append((str(src), "déjà présent dans l'inbox"))
                    continue
            except OSError:
                pass
            i = 1
            while dest.exists():
                dest = dest_dir / f"{src.stem}__{i}{src.suffix}"
                i += 1
        try:
            shutil.copy2(src, dest)  # copie uniquement : la source n'est jamais modifiée
            copies.append({"source": str(src), "destination": str(dest)})
        except OSError as e:
            erreurs.append(f"{src} : {e}")
    return {"dossier": str(dest_dir), "copies": copies, "ignores": ignores, "erreurs": erreurs}
