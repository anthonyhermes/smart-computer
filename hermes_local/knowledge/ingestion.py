"""
Ingestion unique et tri exhaustif des documents (Hermes Local).

Section TRI dédiée : un seul dossier d'entrée, Config.INGEST_DIR
(~/.hermes_local/tri/input/ ; l'ancienne ~/.hermes_local/inbox est migrée
automatiquement). `ingérer()` scanne chaque fichier déposé :

    1. EXTRACTION du contenu (texte PDF/DOCX/PPTX/HTML/TXT via knowledge_base,
       OCR si PDF scanné ou image) — un fichier au nom opaque
       (ex: 3245824689.pdf) est donc classé sur son CONTENU, pas son nom
    2. CLASSIFICATION par règles (mots-clés, racines : REGLES par défaut +
       règles perso `<BASE_DIR>/regles_classement.json`, prioritaires) + IA
       locale en appoint si aucune règle ne matche → espace "pro" ou "prive",
       catégorie, indicateur "sensible" (fiscal/banque/paie/médical)
    3. DÉPLACEMENT vers espace_pro/documents/<categorie>/,
       espace_prive/<categorie>/ ou — si sensible et mode "dossier" (défaut) —
       espace_prive/verrouille/<categorie>/
    4. INDEXATION dans la base de connaissances : collection `hermes_kb_pro` ou
       `hermes_kb_prive` selon l'espace (ou collection explicite). En mode
       "dossier", les sensibles sont AUSSI indexés (KB locale) : ils restent
       accessibles une fois triés.
    5. PROTECTION des sensibles selon Config.SENSIBLE_MODE :
       - "dossier" (défaut) : le dossier verrouille/ est verrouillé (chmod 700),
         les fichiers restent EN CLAIR (le verrouillage porte sur le dossier,
         pas sur chaque document) ;
       - "fichier" : chiffrement au repos (.enc, LocalCrypto), non indexé
         (comportement historique, `cli.py ingest --mode-sensible fichier`).

Le scheduler (action "ingest_dossier" sans paramètre) pointe par défaut
sur tri/input/. `cli.py ingest --dry-run` classe sans rien déplacer.

Compatibilité : Python 3.12+
"""

import json
import logging
import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

DEFAULT_INGEST_DIR = Config.INGEST_DIR

# Règles de classement : espace + catégorie + sensibilité + mots-clés (racines)
REGLES = [
    {"espace": "prive", "categorie": "fiscal", "sensible": True, "mots": [
        "impôt", "impots", "avis d'imposition", "cerfa", "déclaration fiscale", "revenus",
        "case 1aj", "case 2dc", "taxe foncière", "2042", "2044", "préélèvement", "acompte"]},
    {"espace": "prive", "categorie": "banque", "sensible": True, "mots": [
        "relevé bancaire", "rib", "iban", "compte bancaire", "solde", "virement", "carte bancaire"]},
    {"espace": "prive", "categorie": "paie", "sensible": True, "mots": [
        "fiche de paie", "bulletin de paie", "salaire", "net à payer", "employeur", "cotisations"]},
    {"espace": "prive", "categorie": "medical", "sensible": True, "mots": [
        "ordonnance", "analyse médicale", "radiographie", "consultation", "médecin",
        "remboursement", "mutuelle", "santé"]},
    {"espace": "prive", "categorie": "administratif", "sensible": False, "mots": [
        "carte d'identité", "passeport", "attestation", "justificatif de domicile", "acte de naissance"]},
    {"espace": "prive", "categorie": "finances", "sensible": False, "mots": [
        "budget", "dépense", "recette", "courses", "facture électricité", "facture eau", "assurance habitation"]},
    {"espace": "prive", "categorie": "voyages", "sensible": False, "mots": [
        "réservation", "hôtel", "billet d'avion", "itinéraire", "voyage"]},
    {"espace": "prive", "categorie": "notes", "sensible": False, "mots": [
        "idée", "pense-bête", "à faire", "note", "journal"]},
    {"espace": "pro", "categorie": "contrats", "sensible": False, "mots": [
        "contrat", "avenant", "conditions générales", "clause", "prestataire", "bail", "engagement"]},
    {"espace": "pro", "categorie": "devis-factures", "sensible": False, "mots": [
        "devis", "facture", "bon de commande", "montant ht", "tva", "règlement", "échéance de paiement"]},
    {"espace": "pro", "categorie": "reunions", "sensible": False, "mots": [
        "compte rendu", "compte-rendu", "réunion", "ordre du jour", "participants", "pv"]},
    {"espace": "pro", "categorie": "rapports", "sensible": False, "mots": [
        "rapport", "bilan", "chiffre d'affaires", "kpi", "indicateurs", "tableau de bord"]},
    {"espace": "pro", "categorie": "clients", "sensible": False, "mots": [
        "client", "prospect", "carnet d'adresses", "société", "relance"]},
    {"espace": "pro", "categorie": "projets", "sensible": False, "mots": [
        "projet", "cahier des charges", "jalon", "planning", "livrable", "maquette"]},
]

FICHIER_REGLES_UTILISATEUR = "regles_classement.json"  # sous Config.BASE_DIR, jamais committé


def charger_regles_utilisateur(base_dir=None) -> List[Dict[str, Any]]:
    """
    Règles de classement personnalisées : fichier JSON local
    `<BASE_DIR>/regles_classement.json` — liste de règles au même format que
    REGLES : {"espace": "pro"|"prive", "categorie": "...", "sensible": bool,
    "mots": [...]}. Fichier invalide ou absent → liste vide (défaut seulement).
    """
    p = (Path(base_dir) if base_dir else Path(Config.BASE_DIR)) / FICHIER_REGLES_UTILISATEUR
    if not p.is_file():
        return []
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError) as e:
        logger.warning("Règles personnalisées illisibles (%s) : %s", p, e)
        return []
    regles = []
    for r in data if isinstance(data, list) else []:
        if (isinstance(r, dict) and r.get("espace") in ("pro", "prive")
                and r.get("categorie") and isinstance(r.get("mots"), list)):
            regles.append({
                "espace": r["espace"],
                "categorie": str(r["categorie"]).lower(),
                "sensible": bool(r.get("sensible", False)),
                "mots": [str(m).lower() for m in r["mots"]],
            })
    return regles


def toutes_regles() -> List[Dict[str, Any]]:
    """Règles utilisateur (prioritaires, en tête) + règles par défaut."""
    return charger_regles_utilisateur() + REGLES


def categories_ia() -> List[tuple]:
    """Catégories (espace, categorie) proposées au modèle local."""
    return sorted({(r["espace"], r["categorie"]) for r in toutes_regles()})

_PROMPT_IA = """
Tu classes un document. Voici les catégories possibles (espace, categorie) :
{categories}

Règles : "fiscal", "banque", "paie", "medical" sont sensibles (données personnelles chiffrées).
Retourne UNIQUEMENT un JSON : {{"espace": "pro"|"prive", "categorie": "...", "sensible": true|false}}

Nom du fichier : {nom}
Début du contenu :
{texte}
"""


def _stems(texte: str) -> set:
    return {t[:5] for t in re.findall(r"\w+", (texte or "").lower()) if len(t) > 2}


def _texte_apercu(path: Path, max_chars: int = 4000) -> str:
    """Extrait le début du contenu d'un fichier (OCR compris si scanné).

    PDF scanné : l'OCR est limité aux Config.OCR_PREVIEW_MAX_PAGES premières
    pages (suffisant pour classer) ; l'indexation KB relit tout le document.
    """
    try:
        from hermes_local.knowledge.knowledge_base import extract_text_from_file
        return extract_text_from_file(path, max_pages=Config.OCR_PREVIEW_MAX_PAGES)[:max_chars]
    except Exception as e:
        logger.info("Extraction impossible pour %s (%s)", path.name, e)
        return ""


def _score_regles(texte: str, nom: str) -> List[tuple]:
    """Score chaque règle sur le contenu + le nom de fichier. Retourne [(score, regle, methode)]."""
    contenu = _stems(texte)
    fichier = _stems(nom)
    scores = []
    for regle in toutes_regles():
        s = 0
        for mot in regle["mots"]:
            tige = mot[:5]
            if any(t.startswith(tige) for t in contenu):
                s += 2
            if any(t.startswith(tige) for t in fichier):
                s += 1
        if s > 0:
            scores.append((s, regle, "mots-cles"))
    scores.sort(key=lambda x: -x[0])
    return scores


def _classer_ia(nom: str, texte: str) -> Optional[Dict[str, Any]]:
    """
    Classification par le modèle local quand les règles ne matchent rien.

    GARDE-FOU : le contenu d'un document ne doit JAMAIS partir sur une API
    externe, même si une clé Mistral est configurée — on force le mode local
    (Ollama uniquement) pendant l'appel.
    """
    from hermes_local.core.ia_local import ia_manager
    cats = "\n".join(f'- {e} / {c}' for e, c in categories_ia())
    precedent = ia_manager.mistral.api_key
    ia_manager.mistral.api_key = None  # 100 % local, inconditionnel
    try:
        reponse, source = ia_manager.generate(
            _PROMPT_IA.format(categories=cats, nom=nom, texte=texte[:3000]), temperature=0.1
        )
    finally:
        ia_manager.mistral.api_key = precedent
    if not reponse:
        return None
    try:
        match = re.search(r"\{.*\}", reponse, re.DOTALL)
        data = json.loads(match.group() if match else reponse)
        espace = data.get("espace")
        categorie = str(data.get("categorie", "")).lower()
        if espace in ("pro", "prive") and categorie:
            return {"espace": espace, "categorie": categorie,
                    "sensible": bool(data.get("sensible", espace == "prive")),
                    "methode": f"ia ({source})"}
    except (json.JSONDecodeError, AttributeError):
        logger.warning("Classification IA illisible pour %s", nom)
    return None


def classer_fichier(path, use_ia: bool = True) -> Dict[str, Any]:
    """
    Classe un fichier par son CONTENU (extrait, OCR si scanné), pas seulement son nom.
    Retourne {espace, categorie, sensible, methode, apercu}.
    """
    path = Path(path)
    texte = _texte_apercu(path)
    scores = _score_regles(texte, path.name)
    if scores:
        score, regle, methode = scores[0]
        return {"espace": regle["espace"], "categorie": regle["categorie"],
                "sensible": regle["sensible"], "methode": f"{methode} (score {score})",
                "apercu": texte[:200]}
    if use_ia and texte.strip():
        res = _classer_ia(path.name, texte)
        if res:
            res["apercu"] = texte[:200]
            return res
    # Défaut sûr : privé, non classé, non sensible (mais on peut chiffrer à la demande)
    return {"espace": "prive", "categorie": "autres", "sensible": False,
            "methode": "defaut (aucun mot-clé)", "apercu": texte[:200]}


@dataclass
class ResultatTri:
    source: str
    destination: Optional[str]
    espace: str
    categorie: str
    sensible: bool
    methode: str
    indexe: bool = False
    chiffre: bool = False
    verrouille: bool = False
    erreur: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {"source": self.source, "destination": self.destination,
                "espace": self.espace, "categorie": self.categorie,
                "sensible": self.sensible, "methode": self.methode,
                "indexe": self.indexe, "chiffre": self.chiffre,
                "verrouille": self.verrouille, "erreur": self.erreur}


def _destination(path: Path, espace: str, categorie: str, sensible: bool = False,
                 mode_sensible: Optional[str] = None) -> Path:
    """Destination de tri. En mode "dossier" (défaut), une catégorie privée
    sensible part dans espace_prive/verrouille/<categorie>/ (dossier verrouillé)."""
    mode = mode_sensible or Config.SENSIBLE_MODE
    if espace == "pro":
        return Config.PRO_DOCS_DIR / categorie / path.name
    if sensible and mode != "fichier":
        return Config.PRIVE_VERROUILLE_DIR / categorie / path.name
    return Config.PRIVE_DIR / categorie / path.name


def ingerer(dossier: Optional[Path] = None, dry_run: bool = False,
            indexer: bool = True, chiffrer_sensibles: bool = True,
            use_ia: bool = True, collection: Optional[str] = None,
            crypto=None, mode_sensible: Optional[str] = None) -> List[ResultatTri]:
    """
    Traite tout le contenu du dossier d'ingestion (défaut : Config.INGEST_DIR
    = ~/.hermes_local/tri/input ; l'ancienne inbox est migrée d'abord).

    dry_run=True : classe et rapporte sans rien déplacer.
    collection=None : routage par espace (hermes_kb_pro / hermes_kb_prive) ;
    sinon collection explicite pour tous les fichiers indexés.
    mode_sensible=None : Config.SENSIBLE_MODE ("dossier" : dossier verrouillé,
    fichiers en clair et indexés ; "fichier" : .enc si chiffrer_sensibles).
    """
    if dossier is None:
        from hermes_local.espaces.espaces import migrer_inbox_legacy
        migrer_inbox_legacy()
    dossier = Path(dossier or DEFAULT_INGEST_DIR)
    mode = mode_sensible or Config.SENSIBLE_MODE
    resultats: List[ResultatTri] = []
    if not dossier.is_dir():
        logger.warning("Dossier d'ingestion inexistant : %s", dossier)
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

    for f in sorted(dossier.iterdir()):
        if not f.is_file() or f.name.startswith("."):
            continue
        try:
            cls = classer_fichier(f, use_ia=use_ia)
        except Exception as e:
            resultats.append(ResultatTri(source=str(f), destination=None, espace="?",
                                         categorie="erreur", sensible=False,
                                         methode="erreur", erreur=str(e)))
            continue

        res = ResultatTri(source=str(f), destination=None, espace=cls["espace"],
                          categorie=cls["categorie"], sensible=cls["sensible"],
                          methode=cls["methode"])

        if dry_run:
            resultats.append(res)
            continue

        if cls["sensible"] and mode == "dossier":
            # Mode "dossier" (défaut) : fichier EN CLAIR dans espace_prive/verrouille/
            # <categorie>/ dont le dossier est verrouillé (chmod 700) — le document
            # reste accessible une fois trié, et il est indexé dans la KB privée.
            dest = _destination(f, cls["espace"], cls["categorie"],
                                sensible=True, mode_sensible=mode)
            dest.parent.mkdir(parents=True, exist_ok=True)
            from hermes_local.espaces.espaces import verrouiller_dossier
            verrouiller_dossier(Config.PRIVE_VERROUILLE_DIR)
            verrouiller_dossier(dest.parent)
            shutil.move(str(f), str(dest))
            res.destination = str(dest)
            res.verrouille = True
            kb = _kb_pour(cls["espace"])
            if kb is not None:
                try:
                    kb.add_file(dest, metadata={"espace": cls["espace"],
                                                "categorie": cls["categorie"],
                                                "sensible": True})
                    res.indexe = True
                except Exception as e:
                    logger.info("Indexation KB de %s : %s", dest.name, e)
                    res.erreur = f"indexation : {e}"
        else:
            dest = _destination(f, cls["espace"], cls["categorie"],
                                sensible=cls["sensible"], mode_sensible=mode)
            dest.parent.mkdir(parents=True, exist_ok=True)

            if cls["sensible"] and chiffrer_sensibles:
                # Mode "fichier" (historique) : chiffré au repos (.enc), le clair est
                # supprimé, PAS indexé (kb add manuel possible).
                try:
                    from hermes_local.securite.crypto import LocalCrypto
                    c = crypto or LocalCrypto()
                    enc = c.encrypt_file(f, dst=dest.with_name(dest.name + ".enc"))
                    f.unlink()  # le clair est supprimé de l'inbox, seul le .enc est conservé
                    res.destination = str(enc)
                    res.chiffre = True
                except Exception as e:
                    res.erreur = f"chiffrement : {e}"
                    shutil.move(str(f), str(dest))
                    res.destination = str(dest)
            else:
                shutil.move(str(f), str(dest))
                res.destination = str(dest)
                kb = _kb_pour(cls["espace"])
                if kb is not None:
                    try:
                        kb.add_file(dest, metadata={"espace": cls["espace"],
                                                    "categorie": cls["categorie"]})
                        res.indexe = True
                    except Exception as e:
                        logger.info("Indexation KB de %s : %s", dest.name, e)
                        res.erreur = f"indexation : {e}"

        resultats.append(res)
    return resultats
