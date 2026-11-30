"""
Ingestion unique et tri exhaustif des documents (Hermes Local).

Section TRI dédiée : un seul dossier d'entrée, Config.INGEST_DIR
(~/.hermes_local/tri/input/ ; l'ancienne ~/.hermes_local/inbox est migrée
automatiquement). `ingérer()` scanne chaque fichier déposé :

    1. EXTRACTION du contenu (texte PDF/DOCX/PPTX/HTML/TXT via knowledge_base,
       OCR si PDF scanné ou image) — un fichier au nom opaque
       (ex: 3245824689.pdf) est donc classé sur son CONTENU, pas son nom
    2. CLASSIFICATION par règles (mots-clés, racines : REGLES par défaut +
       règles perso `<BASE_DIR>/regles_classement.json`, prioritaires) puis
       RAPPROCHEMENT ENTITÉS Hermes (contacts / projets / dossiers validés,
       réutilise le moteur `tri.py` et ses seuils par axe) : correspondance
       claire -> classement direct ; doute -> sas `tri/attente/validation/`
       (validation explicite `cli.py tri valider`, jamais classé à l'aveugle) ;
       IA locale en appoint seulement si rien ne matche → espace "pro" ou
       "prive", catégorie, indicateur "sensible" (fiscal/banque/paie/médical)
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
from datetime import datetime
from pathlib import Path
from hermes_local.knowledge import tri as _tri_mod
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config


def stats_decisions(path: Optional[Path] = None, depuis: Optional[str] = None) -> Dict[str, Any]:
    """Résumé du journal de tri (tri/decisions.jsonl) : totaux, répartition par
    etat/categorie/espace/methode, sensibles, doublons (hash vus > 1 fois) et
    activité par jour sur les 7 derniers jours. `depuis` (AAAA-MM-JJ) filtre
    les entrées antérieures à cette date."""
    import collections
    p = Path(path or (Config.TRI_DIR / "decisions.jsonl"))
    if not p.exists():
        return {"fichier": str(p), "total": 0, "absent": True}
    date_min = None
    if depuis:
        date_min = datetime.fromisoformat(depuis).date()
    total = 0
    by_etat: Dict[str, int] = collections.Counter()
    by_categorie: Dict[str, int] = collections.Counter()
    by_espace: Dict[str, int] = collections.Counter()
    by_methode: Dict[str, int] = collections.Counter()
    by_jour: Dict[str, int] = collections.Counter()
    hashs: Dict[str, int] = collections.Counter()
    sensibles = 0
    with open(p, encoding="utf-8", errors="replace") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                d = json.loads(line)
            except ValueError:
                continue
            ts = d.get("ts")
            jour = None
            if ts:
                try:
                    jour = datetime.fromisoformat(ts).date()
                except ValueError:
                    jour = None
            if date_min is not None and (jour is None or jour < date_min):
                continue
            total += 1
            by_etat[d.get("etat", "?")] += 1
            cat = d.get("categorie") or "?"
            by_categorie[cat] += 1
            esp = d.get("espace") or "?"
            by_espace[esp] += 1
            by_methode[d.get("methode", "?")] += 1
            if d.get("sensible"):
                sensibles += 1
            h = d.get("hash")
            if h:
                hashs[h] += 1
            if jour is not None:
                by_jour[jour.isoformat()] += 1
    doublons = sum(1 for h, n in hashs.items() if n > 1)
    return {
        "fichier": str(p),
        "depuis": depuis,
        "total": total,
        "sensibles": sensibles,
        "doublons_hash": doublons,
        "par_etat": dict(by_etat.most_common()),
        "par_categorie": dict(by_categorie.most_common(10)),
        "par_espace": dict(by_espace.most_common()),
        "par_methode": dict(by_methode.most_common()),
        "par_jour_7j": dict(sorted(by_jour.items())[-7:]),
        "par_semaine": dict(sorted(  # A175 : répartition par semaine ISO
            (f"{y}-S{w:02d}", n) for (y, w), n in collections.Counter(
                datetime.fromisoformat(j).isocalendar()[:2] for j in by_jour
            ).items()
        )),
    }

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
                "categorie": str(r["categorie"]),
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
        # max_pages + max_chars : l'aperçu ne lit que les premières pages et
        # s'arrête à max_chars caractères (early-exit, sans lire tout le PDF)
        return extract_text_from_file(path, max_pages=Config.OCR_PREVIEW_MAX_PAGES,
                                      max_chars=max_chars)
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
        categorie = str(data.get("categorie", ""))
        if espace in ("pro", "prive") and categorie:
            return {"espace": espace, "categorie": categorie,
                    "sensible": bool(data.get("sensible", espace == "prive")),
                    "methode": f"ia ({source})"}
    except (json.JSONDecodeError, AttributeError):
        logger.warning("Classification IA illisible pour %s", nom)
    return None


def _propositions_entites(candidats: List[Any]) -> List[Dict[str, Any]]:
    """Choix proposés pour une validation entité (format tri.py : action/
    chemin/label), triés par axe Projet > Personne puis par score."""
    from hermes_local.knowledge import tri as tri_mod
    props = []
    for c in candidats[:3]:
        ch = tri_mod._relatif(tri_mod.chemin_cible(c))
        props.append({"action": "classer", "chemin": ch,
                      "label": f"Classer dans le dossier existant {ch}"})
    props.append({"action": "attente", "label": "Laisser en attente"})
    return props


def _rapprochement_entites(texte: str, nom: str) -> Optional[Dict[str, Any]]:
    """
    Rapprochement, au moment de l'ingestion classique, entre le document et les
    ENTITÉS connues d'Hermes : contacts (ContactManager), projets
    (ProjectManager) et dossiers Personnes/Projets déjà validés. Réutilise le
    moteur de tri strict (`tri.py`) : mêmes candidats (`_candidats_entites`),
    mêmes seuils par axe (TRI_MIN_CONFIDENCE_AXE) et même écart de doute
    (TRI_MIN_SCORE_GAP), y compris le doute d'espace pro/privé.

    Retourne :
      - None : aucune entité ne correspond (on continue comme avant, IA puis
        défaut) ;
      - {"confiance": True, "espace", "categorie", "methode", "candidats"} :
        correspondance claire -> classement direct ;
      - {"confiance": False, "espace", "categorie", "methode", "candidats",
        "propositions", "doute_espace"} : doute -> validation explicite requise
        (le document part dans le sas du tri strict, JAMAIS classé à l'aveugle
        par l'IA).
    """
    from hermes_local.knowledge import tri as tri_mod
    candidats = tri_mod._candidats_entites(texte, nom)
    if not candidats:
        return None
    candidats.sort(key=lambda c: (-c.score, tri_mod.PRIORITE_AXES.index(c.axe)))
    best = candidats[0]
    second = candidats[1] if len(candidats) > 1 else None
    gap = Config.TRI_MIN_SCORE_GAP
    seuil = float(getattr(Config, "TRI_MIN_CONFIDENCE_AXE", {}).get(best.axe,
                                                                Config.TRI_MIN_CONFIDENCE))
    doute: Dict[str, Any] = {"confiance": False, "espace": best.espace,
                             "categorie": best.categorie, "sensible": False,
                             "candidats": [c.to_dict() for c in candidats[:5]],
                             "propositions": _propositions_entites(candidats),
                             "doute_espace": False}

    # Doute d'espace pro/privé : mêmes seuils que tri.analyser (niveau 1)
    par_espace: Dict[str, Any] = {}
    for c in candidats:  # triés par score décroissant -> 1er = meilleur
        par_espace.setdefault(c.espace, c)
    if len(par_espace) > 1:
        vals = sorted((c.score for c in par_espace.values()), reverse=True)
        if vals[0] - vals[1] < gap:
            doute.update(doute_espace=True,
                         methode=(f"doute pro/prive entités (meilleurs scores {vals[0]:.2f} "
                                  f"vs {vals[1]:.2f}, écart < {gap})"))
            return doute

    if best.score >= seuil and (second is None or best.score - second.score >= gap):
        return {"confiance": True, "espace": best.espace, "categorie": best.categorie,
                "sensible": False,
                "methode": (f"hermes-{best.source} ({best.cible}, score {best.score:.2f} "
                            f">= seuil axe {best.axe} {seuil})"),
                "candidats": [c.to_dict() for c in candidats[:5]]}
    doute["methode"] = (f"doute entité ({best.source} {best.cible}, confiance {best.score:.2f} "
                        f"< seuil {seuil} ou écart < {gap})")
    return doute


def classer_fichier(path, use_ia: bool = True) -> Dict[str, Any]:
    """
    Classe un fichier par son CONTENU (extrait, OCR si scanné), pas seulement son nom.
    Ordre : règles (prioritaires) > entités Hermes connues > IA locale > défaut.
    Retourne {espace, categorie, sensible, methode, apercu} — plus
    "validation_required" et "propositions" si le rapprochement entités bute
    sur un doute (le document doit alors partir dans le sas du tri strict).
    """
    path = Path(path)
    texte = _texte_apercu(path)
    scores = _score_regles(texte, path.name)
    if scores:
        score, regle, methode = scores[0]
        return {"espace": regle["espace"], "categorie": regle["categorie"],
                "sensible": regle["sensible"], "methode": f"{methode} (score {score})",
                "apercu": texte[:200]}

    # Rapprochement entités Hermes AVANT l'IA locale : une correspondance claire
    # avec un contact/projet connu est plus fiable qu'un classement IA ; en cas
    # de doute, validation explicite (sas tri/attente/validation/) plutôt qu'un
    # classement à l'aveugle.
    ent = _rapprochement_entites(texte, path.name)
    if ent is not None:
        return {"espace": ent["espace"], "categorie": ent["categorie"],
                "sensible": False, "methode": ent["methode"],
                "validation_required": not ent.get("confiance", False),
                "candidats": ent.get("candidats", []),
                "propositions": ent.get("propositions", []),
                "doute_espace": ent.get("doute_espace", False),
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


def _vers_sas_validation(f: Path, cls: Dict[str, Any], res: ResultatTri) -> None:
    """
    Doute de rapprochement entités (ingestion classique) : le document part
    INTACT (nom d'origine conservé) dans le sas `tri/attente/validation/`
    (verrouillé chmod 700, NON indexé, aucun dossier créé), avec un sidecar
    `.tri.json` au format du moteur strict — il est donc visible par
    `cli.py tri attente` et tranché par `cli.py tri valider`.

    Logs au hash uniquement (jamais de nom de fichier ni de contenu en clair),
    décision journalisée dans tri/decisions.jsonl (auditabilité).
    """
    from hermes_local.espaces import espaces as espaces_mod
    from hermes_local.knowledge import tri as tri_mod

    attente = Path(Config.TRI_ATTENTE_DIR)
    espaces_mod.verrouiller_dossier(attente)
    dest = tri_mod._eviter_collision(attente / f.name)
    shutil.move(str(f), str(dest))
    hash_ = tri_mod.sha256_fichier(dest)
    date, date_source = tri_mod.date_document(_texte_apercu(dest), dest)
    candidats = cls.get("candidats", [])
    meta = {
        "fichier": str(dest), "nom_original": f.name, "hash": hash_,
        "etat": tri_mod.ETAT_A_VALIDER,
        "espace": cls.get("espace", ""), "categorie": cls.get("categorie", ""),
        "sensible": False,
        "methode": f"ingest rapprochement entités : {cls.get('methode', '')}",
        "candidat": candidats[0] if candidats else None,
        "scores": candidats[:5], "candidats": candidats[:5],
        "seuils": tri_mod._seuils(),
        "propositions": cls.get("propositions", []), "tags": [],
        "doute_espace": cls.get("doute_espace", False),
        "date": date, "date_source": date_source,
        "ts": datetime.now().isoformat(timespec="seconds"),
        "source": "ingest-entites",
    }
    (attente / (dest.name + ".tri.json")).write_text(
        json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    res.destination = str(dest)
    res.methode = (f"{cls.get('methode', '')} -> sas tri/attente/validation "
                   f"(validation requise : cli.py tri valider)")
    tri_mod._journaliser(meta)  # audit : hash uniquement dans les logs


def ingerer(dossier: Optional[Path] = None, dry_run: bool = False,
            indexer: bool = True, chiffrer_sensibles: bool = True,
            use_ia: bool = True, collection: Optional[str] = None,
            crypto=None, mode_sensible: Optional[str] = None,
            taille_max_mo: Optional[float] = None,
            ext_blacklist: Optional[set] = None,
            depuis: Optional[str] = None) -> List[ResultatTri]:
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

    # --- Fix 1b : idempotence du registre (cartouche) ---
    import hashlib as _hashlib
    REGISTRE_PATH = Path(Config.TRI_INDEX_FILE)

    def _charger_registre(p: Path):
        if not p.exists():
            return {}
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            return {}

    def _sha256_fichier(p: Path) -> str:
        h = _hashlib.sha256()
        with open(p, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        return h.hexdigest()

    registre = _charger_registre(REGISTRE_PATH)  # Fix 1b : registry load for idempotency
    # Fix 6d: the registry may be a JSON list (pre-Fix-2 format); normalize to dict
    if isinstance(registre, list):
        registre = {h: None for h in registre}
    doublons_dir = dossier / "_doublons"
    doublons_dir.mkdir(exist_ok=True)
    logger.info("Fix 1b : registre chargé (%d entrées) — _doublons=%s", len(registre), doublons_dir)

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

    import hashlib as _h2
    bl = {e.lower() if e.startswith(".") else f".{e.lower()}" for e in (ext_blacklist or set())}
    depuis_ts = None
    if depuis:
        depuis_ts = datetime.fromisoformat(depuis).timestamp()
    for f in sorted(dossier.iterdir()):
        if not f.is_file() or f.name.startswith("."):
            continue
        # A161/A162/A164 : filtres de lot — ignorés silencieusement (pas traités)
        if bl and f.suffix.lower() in bl:
            logger.info("ingest: %s ignoré (ext blacklistée)", f.name)
            continue
        if taille_max_mo is not None and f.stat().st_size > taille_max_mo * 1e6:
            logger.info("ingest: %s ignoré (%.1f Mo > --taille-max %.1f Mo)",
                        f.name, f.stat().st_size / 1e6, taille_max_mo)
            continue
        if depuis_ts is not None and f.stat().st_mtime < depuis_ts:
            continue
        try:
            # Fix 1b : si déjà indexé, passer sans traitement
            sha = _sha256_fichier(f)
            if sha in registre:
                logger.info("DEBUG sha=%s registre_has=%s file=%s", sha[:12], sha in registre, f)
                shutil.move(str(f), str(doublons_dir / f.name))
                logger.info("%s : déjà indexé — déplacé vers _doublons (idempotence Fix 1b)", f.name)
                continue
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

        if cls.get("validation_required"):
            # Rapprochement entités ambigu : PAS de classement à l'aveugle —
            # le document part intact dans le sas du tri strict, sidecar avec
            # le POURQUOI (candidats + scores), tranché par tri valider.
            _vers_sas_validation(f, cls, res)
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
            registre[sha] = str(dest)
            _tri_mod.marquer_indexe(sha, str(dest), meta=None)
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
                registre[sha] = str(dest)
                _tri_mod.marquer_indexe(sha, str(dest), meta=None)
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
