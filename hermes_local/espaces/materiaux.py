"""
Domaine « Matériaux & compatibilité produits » (chantier C22, lot 9).

Données embarquées (stdlib uniquement) et calculs 100 % déterministes :
- TABLE_COMPATIBILITE : matériau x produit -> note A/B/C/D (A=excellent, D=à proscrire)
- LIMITES_MATERIAUX  : T_max (°C), P_max à 20 °C (bar), Rm (MPa) par matériau
- DENSITES           : kg/m3 par matériau
- poids des tuyaux / tôles / profilés IPE-UPN-HEA (table simplifiée)
- sectionnement tuyauterie (formule de Barlow simplifiée)
- choix de matériau pour une filière multi-produits

ATTENTION : toutes les données sont INDICATIVES (abaques usuels) — valider
systématiquement avec les fiches fournisseurs et les normes applicables
(EN 10216, ASME B31.3, etc.) avant toute décision de chantier.

Compatibilité : Python 3.12+. Aucun appel LLM dans les calculs métier.
"""

from __future__ import annotations

import math
import unicodedata
from typing import Any, Dict, List, Tuple


class MateriauxError(Exception):
    """Erreur du domaine matériaux (matériau/produit/forme/DN inconnu, cotes invalides)."""


# ---------------------------------------------------------------------------
# Référentiels : matériaux et produits
# ---------------------------------------------------------------------------

MATERIAUX: List[str] = [
    "inox_316l", "inox_304", "pvc", "cpvc", "pp", "pvdf", "ptfe", "pe",
    "epdm", "fkm", "nbr", "acier_carbone", "fonte", "hastelloy_c", "titane",
]

PRODUITS: List[str] = [
    "h2so4", "hcl", "hno3", "hf", "h3po4", "naoh", "naocl", "cl2",
    "fecl3", "h2o2", "acide_acetique", "nacl", "solvants", "eau",
]

NOTES: Dict[str, int] = {"A": 4, "B": 3, "C": 2, "D": 1}
NOTE_LIBELLE: Dict[str, str] = {
    "A": "excellent",
    "B": "bon",
    "C": "passable — précautions requises",
    "D": "à proscrire",
}
_DEGRA = {"A": "B", "B": "C", "C": "D", "D": "D"}

ALIAS_MATERIAUX: Dict[str, str] = {
    "316l": "inox_316l", "316": "inox_316l", "inox_316": "inox_316l",
    "304": "inox_304", "inox": "inox_304",
    "acier": "acier_carbone", "carbone": "acier_carbone", "s235": "acier_carbone",
    "fonte_grise": "fonte", "gg25": "fonte", "fonte_gg25": "fonte",
    "hastelloy": "hastelloy_c", "c276": "hastelloy_c", "c_276": "hastelloy_c",
    "teflon": "ptfe", "viton": "fkm", "buna_n": "nbr", "buna": "nbr",
    "hdpe": "pe", "pehd": "pe", "polyethylene": "pe", "pe80": "pe", "pe100": "pe",
    "polypropylene": "pp", "upvc": "pvc", "u_pvc": "pvc", "pvc_u": "pvc",
    "pvc_surlochlore": "cpvc",
}

ALIAS_PRODUITS: Dict[str, str] = {
    "acide_sulfurique": "h2so4", "sulfurique": "h2so4",
    "acide_chlorhydrique": "hcl", "chlorhydrique": "hcl",
    "acide_nitrique": "hno3", "nitrique": "hno3",
    "acide_fluorhydrique": "hf", "fluorhydrique": "hf",
    "acide_phosphorique": "h3po4", "phosphorique": "h3po4",
    "soude": "naoh", "hydroxyde_de_sodium": "naoh",
    "javel": "naocl", "hypochlorite": "naocl", "hypochlorite_de_sodium": "naocl",
    "chlore": "cl2",
    "chlorure_ferrique": "fecl3", "ferrique": "fecl3",
    "peroxyde": "h2o2", "peroxyde_d_hydrogene": "h2o2", "eau_oxygenee": "h2o2",
    "acetique": "acide_acetique", "vinaigre": "acide_acetique",
    "saumure": "nacl", "sel": "nacl", "chlorure_de_sodium": "nacl",
    "solvant": "solvants", "hydrocarbures": "solvants",
    "h2o": "eau", "eau_claire": "eau",
}


def _normaliser(texte: str) -> str:
    """Normalise un nom : minuscules, ASCII, espaces/tirets -> underscore."""
    t = unicodedata.normalize("NFKD", str(texte)).encode("ascii", "ignore").decode("ascii")
    return t.strip().lower().replace(" ", "_").replace("-", "_").replace("/", "_")


def normaliser_materiau(materiau: str) -> str:
    """Retourne le nom canonique d'un matériau (lève les alias usuels)."""
    n = _normaliser(materiau)
    m = ALIAS_MATERIAUX.get(n, n)
    if m not in MATERIAUX:
        raise MateriauxError(
            f"matériau inconnu : {materiau!r} (attendu : {', '.join(MATERIAUX)})")
    return m


def normaliser_produit(produit: str) -> str:
    """Retourne le nom canonique d'un produit chimique (lève les alias usuels)."""
    n = _normaliser(produit)
    p = ALIAS_PRODUITS.get(n, n)
    if p not in PRODUITS:
        raise MateriauxError(
            f"produit inconnu : {produit!r} (attendu : {', '.join(PRODUITS)})")
    return p


def liste_materiaux() -> List[str]:
    """Liste des matériaux référencés (copie)."""
    return list(MATERIAUX)


def liste_produits() -> List[str]:
    """Liste des produits référencés (copie)."""
    return list(PRODUITS)


# ---------------------------------------------------------------------------
# TABLE_COMPATIBILITE : materiau -> produit -> {"note": A-D, "commentaire": str}
# Notes de référence (conditions usuelles) ; des règles déterministes de
# concentration/température affinent ensuite la note (voir compatibilite()).
# ---------------------------------------------------------------------------

TABLE_COMPATIBILITE: Dict[str, Dict[str, Dict[str, str]]] = {
    "inox_316l": {
        "h2so4": {"note": "A", "commentaire": "excellent à froid ; surveiller au-delà de 60 °C"},
        "hcl": {"note": "B", "commentaire": "piqûres possibles (chlorures) ; limiter T et concentration"},
        "hno3": {"note": "A", "commentaire": "excellente tenue, même chaud (installations nitriques)"},
        "hf": {"note": "D", "commentaire": "acide fluorhydrique : attaque les inox"},
        "h3po4": {"note": "B", "commentaire": "bonne tenue dilué ; surveiller à chaud"},
        "naoh": {"note": "A", "commentaire": "excellente tenue jusqu'à ~50 % et 80 °C"},
        "naocl": {"note": "B", "commentaire": "risque de corrosion caverneuse (crevices)"},
        "cl2": {"note": "C", "commentaire": "chlore humide acceptable ; éviter le chlore sec à chaud"},
        "fecl3": {"note": "C", "commentaire": "piqûres par Fe3+ ; préférer PP/PVDF pour le stockage"},
        "h2o2": {"note": "B", "commentaire": "bonne tenue ; éviter les contaminations métalliques"},
        "acide_acetique": {"note": "A", "commentaire": "excellente tenue"},
        "nacl": {"note": "C", "commentaire": "piqûres au-delà de ~40-60 °C (eau de mer chaude)"},
        "solvants": {"note": "A", "commentaire": "inerte"},
        "eau": {"note": "A", "commentaire": "inerte"},
    },
    "inox_304": {
        "h2so4": {"note": "A", "commentaire": "excellent à froid"},
        "hcl": {"note": "C", "commentaire": "chlorures : piqûres fréquentes ; préférer 316L ou plastique"},
        "hno3": {"note": "A", "commentaire": "excellente tenue"},
        "hf": {"note": "D", "commentaire": "acide fluorhydrique : à proscrire"},
        "h3po4": {"note": "B", "commentaire": "bonne tenue dilué"},
        "naoh": {"note": "A", "commentaire": "excellente tenue"},
        "naocl": {"note": "C", "commentaire": "corrosion caverneuse possible"},
        "cl2": {"note": "C", "commentaire": "chlore humide ; éviter à chaud"},
        "fecl3": {"note": "D", "commentaire": "piqûres sévères par Fe3+"},
        "h2o2": {"note": "B", "commentaire": "bonne tenue"},
        "acide_acetique": {"note": "A", "commentaire": "excellente tenue"},
        "nacl": {"note": "C", "commentaire": "piqûres au-delà de ~40 °C"},
        "solvants": {"note": "A", "commentaire": "inerte"},
        "eau": {"note": "A", "commentaire": "inerte"},
    },
    "pvc": {
        "h2so4": {"note": "A", "commentaire": "excellent jusqu'à ~70 % ; déclassé au-delà"},
        "hcl": {"note": "C", "commentaire": "tenue correcte à froid ; joints/soudures sensibles"},
        "hno3": {"note": "C", "commentaire": "oxydation du PVC par l'acide concentré"},
        "hf": {"note": "B", "commentaire": "bonne tenue dilué (jusqu'à ~50 %)"},
        "h3po4": {"note": "A", "commentaire": "excellente tenue"},
        "naoh": {"note": "A", "commentaire": "excellente tenue jusqu'à 50 %"},
        "naocl": {"note": "B", "commentaire": "tenue correcte ; éviter chaud"},
        "cl2": {"note": "D", "commentaire": "chlore : attaque et fragilisation"},
        "fecl3": {"note": "B", "commentaire": "bonne tenue en solution aqueuse"},
        "h2o2": {"note": "B", "commentaire": "tenue correcte dilué"},
        "acide_acetique": {"note": "B", "commentaire": "bonne tenue dilué"},
        "nacl": {"note": "A", "commentaire": "inerte"},
        "solvants": {"note": "D", "commentaire": "gonflement/dissolution (cétones, esters, aromatiques)"},
        "eau": {"note": "A", "commentaire": "inerte"},
    },
    "cpvc": {
        "h2so4": {"note": "B", "commentaire": "bonne tenue jusqu'à ~70 % ; au-delà déclassé"},
        "hcl": {"note": "C", "commentaire": "tenue correcte ; surveiller à chaud"},
        "hno3": {"note": "C", "commentaire": "oxydation possible concentré"},
        "hf": {"note": "B", "commentaire": "bonne tenue dilué"},
        "h3po4": {"note": "A", "commentaire": "excellente tenue"},
        "naoh": {"note": "A", "commentaire": "excellente tenue"},
        "naocl": {"note": "B", "commentaire": "tenue correcte"},
        "cl2": {"note": "D", "commentaire": "chlore : à proscrire"},
        "fecl3": {"note": "B", "commentaire": "bonne tenue"},
        "h2o2": {"note": "B", "commentaire": "tenue correcte"},
        "acide_acetique": {"note": "B", "commentaire": "bonne tenue dilué"},
        "nacl": {"note": "A", "commentaire": "inerte"},
        "solvants": {"note": "D", "commentaire": "gonflement"},
        "eau": {"note": "A", "commentaire": "inerte"},
    },
    "pp": {
        "h2so4": {"note": "A", "commentaire": "excellente tenue"},
        "hcl": {"note": "A", "commentaire": "excellente tenue"},
        "hno3": {"note": "B", "commentaire": "oxydation lente concentré chaud"},
        "hf": {"note": "B", "commentaire": "bonne tenue dilué"},
        "h3po4": {"note": "A", "commentaire": "excellente tenue"},
        "naoh": {"note": "A", "commentaire": "excellente tenue"},
        "naocl": {"note": "B", "commentaire": "tenue correcte ; éviter chaud"},
        "cl2": {"note": "D", "commentaire": "chlore : à proscrire"},
        "fecl3": {"note": "A", "commentaire": "excellente tenue (stockage coagulant)"},
        "h2o2": {"note": "B", "commentaire": "tenue correcte dilué"},
        "acide_acetique": {"note": "A", "commentaire": "excellente tenue"},
        "nacl": {"note": "A", "commentaire": "inerte"},
        "solvants": {"note": "C", "commentaire": "gonflement partiel (hydrocarbures chauds)"},
        "eau": {"note": "A", "commentaire": "inerte"},
    },
    "pvdf": {
        "h2so4": {"note": "A", "commentaire": "excellente tenue même concentré"},
        "hcl": {"note": "A", "commentaire": "excellente tenue"},
        "hno3": {"note": "A", "commentaire": "excellente tenue"},
        "hf": {"note": "A", "commentaire": "excellente tenue dilué"},
        "h3po4": {"note": "A", "commentaire": "excellente tenue"},
        "naoh": {"note": "B", "commentaire": "attaque lente par les bases fortes chaudes"},
        "naocl": {"note": "B", "commentaire": "tenue correcte"},
        "cl2": {"note": "A", "commentaire": "excellente tenue (chlore humide)"},
        "fecl3": {"note": "A", "commentaire": "excellente tenue"},
        "h2o2": {"note": "A", "commentaire": "excellente tenue"},
        "acide_acetique": {"note": "A", "commentaire": "excellente tenue"},
        "nacl": {"note": "A", "commentaire": "inerte"},
        "solvants": {"note": "A", "commentaire": "excellente tenue (solvants halogénés compris)"},
        "eau": {"note": "A", "commentaire": "inerte"},
    },
    "ptfe": {
        "h2so4": {"note": "A", "commentaire": "inertie quasi universelle"},
        "hcl": {"note": "A", "commentaire": "inertie quasi universelle"},
        "hno3": {"note": "A", "commentaire": "inertie quasi universelle"},
        "hf": {"note": "A", "commentaire": "excellent (référence pour HF)"},
        "h3po4": {"note": "A", "commentaire": "inertie quasi universelle"},
        "naoh": {"note": "A", "commentaire": "inertie quasi universelle"},
        "naocl": {"note": "A", "commentaire": "inertie quasi universelle"},
        "cl2": {"note": "A", "commentaire": "inertie quasi universelle"},
        "fecl3": {"note": "A", "commentaire": "inertie quasi universelle"},
        "h2o2": {"note": "A", "commentaire": "inertie quasi universelle"},
        "acide_acetique": {"note": "A", "commentaire": "inertie quasi universelle"},
        "nacl": {"note": "A", "commentaire": "inerte"},
        "solvants": {"note": "A", "commentaire": "inertie quasi universelle"},
        "eau": {"note": "A", "commentaire": "inerte"},
    },
    "pe": {
        "h2so4": {"note": "A", "commentaire": "excellente tenue"},
        "hcl": {"note": "A", "commentaire": "excellente tenue"},
        "hno3": {"note": "C", "commentaire": "oxydation concentré chaud"},
        "hf": {"note": "B", "commentaire": "bonne tenue dilué"},
        "h3po4": {"note": "A", "commentaire": "excellente tenue"},
        "naoh": {"note": "A", "commentaire": "excellente tenue"},
        "naocl": {"note": "B", "commentaire": "tenue correcte"},
        "cl2": {"note": "D", "commentaire": "chlore : à proscrire"},
        "fecl3": {"note": "A", "commentaire": "excellente tenue"},
        "h2o2": {"note": "B", "commentaire": "tenue correcte dilué"},
        "acide_acetique": {"note": "A", "commentaire": "excellente tenue"},
        "nacl": {"note": "A", "commentaire": "inerte"},
        "solvants": {"note": "C", "commentaire": "gonflement (hydrocarbures)"},
        "eau": {"note": "A", "commentaire": "inerte"},
    },
    "epdm": {
        "h2so4": {"note": "B", "commentaire": "dilué froid ; éviter chaud/concentré"},
        "hcl": {"note": "B", "commentaire": "dilué froid acceptable"},
        "hno3": {"note": "D", "commentaire": "acides oxydants : gonflement/fragilisation"},
        "hf": {"note": "D", "commentaire": "à proscrire"},
        "h3po4": {"note": "B", "commentaire": "tenue correcte dilué"},
        "naoh": {"note": "A", "commentaire": "excellente tenue (joints de soude)"},
        "naocl": {"note": "B", "commentaire": "tenue correcte"},
        "cl2": {"note": "D", "commentaire": "à proscrire"},
        "fecl3": {"note": "B", "commentaire": "tenue correcte"},
        "h2o2": {"note": "C", "commentaire": "vieillissement oxydatif"},
        "acide_acetique": {"note": "B", "commentaire": "tenue correcte dilué"},
        "nacl": {"note": "A", "commentaire": "inerte"},
        "solvants": {"note": "D", "commentaire": "gonflement important (huiles, hydrocarbures)"},
        "eau": {"note": "A", "commentaire": "excellente tenue (eau chaude sanitaire)"},
    },
    "fkm": {
        "h2so4": {"note": "A", "commentaire": "excellente tenue même concentré"},
        "hcl": {"note": "A", "commentaire": "excellente tenue"},
        "hno3": {"note": "A", "commentaire": "excellente tenue"},
        "hf": {"note": "B", "commentaire": "bonne tenue dilué"},
        "h3po4": {"note": "A", "commentaire": "excellente tenue"},
        "naoh": {"note": "C", "commentaire": "bases fortes/amines : dégradation"},
        "naocl": {"note": "C", "commentaire": "tenue moyenne"},
        "cl2": {"note": "B", "commentaire": "tenue correcte"},
        "fecl3": {"note": "A", "commentaire": "excellente tenue"},
        "h2o2": {"note": "B", "commentaire": "tenue correcte dilué"},
        "acide_acetique": {"note": "A", "commentaire": "excellente tenue"},
        "nacl": {"note": "A", "commentaire": "inerte"},
        "solvants": {"note": "A", "commentaire": "excellente tenue (carburants, huiles)"},
        "eau": {"note": "A", "commentaire": "bonne tenue"},
    },
    "nbr": {
        "h2so4": {"note": "C", "commentaire": "concentré : attaque"},
        "hcl": {"note": "C", "commentaire": "dilué froid acceptable"},
        "hno3": {"note": "D", "commentaire": "acides oxydants : à proscrire"},
        "hf": {"note": "D", "commentaire": "à proscrire"},
        "h3po4": {"note": "C", "commentaire": "tenue moyenne"},
        "naoh": {"note": "B", "commentaire": "tenue correcte"},
        "naocl": {"note": "C", "commentaire": "tenue moyenne"},
        "cl2": {"note": "D", "commentaire": "à proscrire"},
        "fecl3": {"note": "C", "commentaire": "tenue moyenne"},
        "h2o2": {"note": "C", "commentaire": "vieillissement"},
        "acide_acetique": {"note": "C", "commentaire": "tenue moyenne"},
        "nacl": {"note": "A", "commentaire": "inerte"},
        "solvants": {"note": "D", "commentaire": "gonflement (huiles, carburants)"},
        "eau": {"note": "A", "commentaire": "bonne tenue"},
    },
    "acier_carbone": {
        "h2so4": {"note": "B", "commentaire": "passivation au-delà de ~65 % (froid) ; concentrations intermédiaires : corrosion sévère"},
        "hcl": {"note": "D", "commentaire": "corrosion rapide"},
        "hno3": {"note": "D", "commentaire": "attaqué sauf très concentré (> ~85 %, passivation)"},
        "hf": {"note": "D", "commentaire": "à proscrire"},
        "h3po4": {"note": "C", "commentaire": "corrosion modérée"},
        "naoh": {"note": "B", "commentaire": "tenue correcte jusqu'à ~50 % et < 60 °C"},
        "naocl": {"note": "C", "commentaire": "corrosion modérée"},
        "cl2": {"note": "D", "commentaire": "chlore : à proscrire (corrosion)"},
        "fecl3": {"note": "D", "commentaire": "corrosion sévère"},
        "h2o2": {"note": "C", "commentaire": "corrosion modérée"},
        "acide_acetique": {"note": "D", "commentaire": "corrosion"},
        "nacl": {"note": "C", "commentaire": "corrosion (eau salée)"},
        "solvants": {"note": "A", "commentaire": "inerte"},
        "eau": {"note": "B", "commentaire": "corrosion aqueuse ; prévoir revêtement/protection cathodique"},
    },
    "fonte": {
        "h2so4": {"note": "C", "commentaire": "passivation au-delà de ~65 % ; sinon attaque (graphitisation)"},
        "hcl": {"note": "D", "commentaire": "corrosion sévère"},
        "hno3": {"note": "D", "commentaire": "à proscrire"},
        "hf": {"note": "D", "commentaire": "à proscrire"},
        "h3po4": {"note": "C", "commentaire": "corrosion modérée"},
        "naoh": {"note": "B", "commentaire": "tenue correcte dilué"},
        "naocl": {"note": "C", "commentaire": "corrosion modérée"},
        "cl2": {"note": "D", "commentaire": "à proscrire"},
        "fecl3": {"note": "D", "commentaire": "corrosion sévère"},
        "h2o2": {"note": "C", "commentaire": "corrosion modérée"},
        "acide_acetique": {"note": "D", "commentaire": "corrosion"},
        "nacl": {"note": "C", "commentaire": "corrosion"},
        "solvants": {"note": "B", "commentaire": "tenue correcte"},
        "eau": {"note": "C", "commentaire": "corrosion ; fonte grise sensible"},
    },
    "hastelloy_c": {
        "h2so4": {"note": "A", "commentaire": "excellente tenue, toutes concentrations"},
        "hcl": {"note": "A", "commentaire": "excellente tenue (référence HCl)"},
        "hno3": {"note": "B", "commentaire": "acides oxydants concentrés : préférer alliages dédiés"},
        "hf": {"note": "A", "commentaire": "excellente tenue"},
        "h3po4": {"note": "A", "commentaire": "excellente tenue"},
        "naoh": {"note": "A", "commentaire": "excellente tenue"},
        "naocl": {"note": "A", "commentaire": "excellente tenue"},
        "cl2": {"note": "A", "commentaire": "excellente tenue"},
        "fecl3": {"note": "A", "commentaire": "excellente tenue (résiste aux piqûres)"},
        "h2o2": {"note": "A", "commentaire": "excellente tenue"},
        "acide_acetique": {"note": "A", "commentaire": "excellente tenue"},
        "nacl": {"note": "A", "commentaire": "excellente tenue"},
        "solvants": {"note": "A", "commentaire": "inerte"},
        "eau": {"note": "A", "commentaire": "inerte"},
    },
    "titane": {
        "h2so4": {"note": "C", "commentaire": "dilué froid acceptable ; concentré chaud : attaque"},
        "hcl": {"note": "C", "commentaire": "dilué froid acceptable ; chaud : piqûres"},
        "hno3": {"note": "A", "commentaire": "excellente tenue (référence HNO3, même bouillant)"},
        "hf": {"note": "D", "commentaire": "à proscrire"},
        "h3po4": {"note": "B", "commentaire": "tenue correcte dilué"},
        "naoh": {"note": "A", "commentaire": "excellente tenue"},
        "naocl": {"note": "A", "commentaire": "excellente tenue (eau de Javel)"},
        "cl2": {"note": "A", "commentaire": "excellente tenue (chlore humide)"},
        "fecl3": {"note": "D", "commentaire": "Fe3+ attaque le titane : à proscrire"},
        "h2o2": {"note": "A", "commentaire": "excellente tenue"},
        "acide_acetique": {"note": "A", "commentaire": "excellente tenue"},
        "nacl": {"note": "A", "commentaire": "excellente tenue (eau de mer)"},
        "solvants": {"note": "A", "commentaire": "inerte"},
        "eau": {"note": "A", "commentaire": "inerte"},
    },
}

# Température au-delà de laquelle la note d'un matériau polymère est dégradée
# d'un cran (à T_max près, géré séparément : note forcée à D).
T_DEGRADATION_COMPAT_C: Dict[str, float] = {
    "pvc": 60.0, "cpvc": 80.0, "pp": 80.0, "pe": 50.0, "pvdf": 100.0,
    "ptfe": 200.0, "epdm": 100.0, "fkm": 150.0, "nbr": 80.0,
}

_PRODUITS_CHLORURES = {"hcl", "nacl", "fecl3", "naocl", "cl2"}
_INOX = {"inox_316l", "inox_304"}


def compatibilite(materiau: str, produit: str, concentration_pct: float = 100.0,
                   temperature_c: float = 20.0) -> Dict[str, Any]:
    """Note de compatibilité matériau x produit, avec ajustements déterministes.

    materiau          : ex. "inox_316l", "PVC", "Téflon" (alias acceptés)
    produit          : ex. "h2so4", "acide chlorhydrique", "javel" (alias acceptés)
    concentration_pct : concentration massique du produit (0 < c <= 100, %)
    temperature_c     : température de service (°C)

    Retourne {"note": "A"|"B"|"C"|"D", "note_libelle", "commentaire",
              "regles_appliquees", "source_table", ...}. Données indicatives.
    """
    m = normaliser_materiau(materiau)
    p = normaliser_produit(produit)
    conc = float(concentration_pct)
    temp = float(temperature_c)
    if not (0.0 < conc <= 100.0):
        raise MateriauxError(f"concentration_pct hors ]0, 100] : {conc}")
    if not (-50.0 <= temp <= 500.0):
        raise MateriauxError(f"temperature_c hors [-50, 500] °C : {temp}")

    cellule = TABLE_COMPATIBILITE[m][p]
    note = cellule["note"]
    commentaire = cellule["commentaire"]
    regles: List[str] = []
    lim = LIMITES_MATERIAUX[m]

    if temp > lim["t_max_c"]:
        note = "D"
        regles.append(f"T = {temp} °C > T_max du matériau ({lim['t_max_c']} °C) -> note D")
    elif m == "acier_carbone" and p == "h2so4":
        if conc >= 65.0:
            note = "B" if temp <= 50.0 else "C"
            regles.append("passivation de l'acier au-delà de ~65 % H2SO4")
        elif conc <= 1.0:
            note = "C"
            regles.append("H2SO4 très dilué (<= 1 %) : corrosion lente")
        else:
            note = "D"
            regles.append("H2SO4 entre ~1 % et 65 % : corrosion sévère de l'acier")
    elif m == "fonte" and p == "h2so4":
        note = "C" if conc >= 65.0 else "D"
        regles.append("passivation de la fonte au-delà de ~65 % H2SO4 ; sinon attaque")
    elif m == "acier_carbone" and p == "hno3":
        note = "C" if conc >= 85.0 else "D"
        regles.append("HNO3 > ~85 % : passivation ; sinon attaque sévère")
    elif m == "pvc" and p == "h2so4":
        if conc > 90.0:
            note = "C"
        elif conc > 70.0:
            note = "B"
        if note != cellule["note"]:
            regles.append(f"PVC / H2SO4 à {conc} % : déclassement par concentration")
    elif m == "cpvc" and p == "h2so4":
        if conc > 70.0:
            note = "C"
            regles.append(f"CPVC / H2SO4 à {conc} % : déclassement par concentration")
    else:
        tdeg = T_DEGRADATION_COMPAT_C.get(m)
        if tdeg is not None and temp > tdeg:
            note = _DEGRA[note]
            regles.append(f"T = {temp} °C > {tdeg} °C : déclassement d'un cran pour {m}")
        elif m in _INOX and p in _PRODUITS_CHLORURES and temp > 40.0:
            note = _DEGRA[note]
            regles.append("chlorures + inox : risque de piqûres au-delà de 40 °C")
        elif m in _INOX and p in ("h2so4", "hf") and temp > 60.0:
            note = _DEGRA[note]
            regles.append("acide fort + inox à chaud (> 60 °C) : attaque")

    return {
        "materiau": m,
        "produit": p,
        "concentration_pct": conc,
        "temperature_c": temp,
        "note": note,
        "note_libelle": NOTE_LIBELLE[note],
        "commentaire": commentaire,
        "regles_appliquees": regles,
        "source_table": "TABLE_COMPATIBILITE embarquée (données indicatives — valider avec les fiches fournisseurs)",
    }


def matrice_compatibilite() -> Dict[str, Dict[str, str]]:
    """Copie de la table des notes de base (materiau -> produit -> note)."""
    return {m: {p: cellule["note"] for p, cellule in ligne.items()}
            for m, ligne in TABLE_COMPATIBILITE.items()}


# ---------------------------------------------------------------------------
# LIMITES_MATERIAUX : T_max (°C), P_max à 20 °C (bar), Rm (MPa)
# ---------------------------------------------------------------------------

LIMITES_MATERIAUX: Dict[str, Dict[str, Any]] = {
    "inox_316l":     {"t_max_c": 550.0, "p_max_bar_20c": 64.0, "rm_mpa": 515.0,
                      "commentaire": "inox austénitique au molybdène (1.4404)"},
    "inox_304":      {"t_max_c": 550.0, "p_max_bar_20c": 64.0, "rm_mpa": 515.0,
                      "commentaire": "inox austénitique (1.4301)"},
    "pvc":           {"t_max_c": 60.0,  "p_max_bar_20c": 16.0, "rm_mpa": 50.0,
                      "commentaire": "PVC-U rigide (tuyauterie pression PN16)"},
    "cpvc":          {"t_max_c": 100.0, "p_max_bar_20c": 16.0, "rm_mpa": 55.0,
                      "commentaire": "PVC surchloré (haute température)"},
    "pp":            {"t_max_c": 100.0, "p_max_bar_20c": 16.0, "rm_mpa": 35.0,
                      "commentaire": "polypropylène (PP-H)"},
    "pvdf":          {"t_max_c": 140.0, "p_max_bar_20c": 16.0, "rm_mpa": 50.0,
                      "commentaire": "PVDF fluoré (chimie agressive)"},
    "ptfe":          {"t_max_c": 260.0, "p_max_bar_20c": 10.0, "rm_mpa": 25.0,
                      "commentaire": "PTFE (Téflon) — joints, revêtements"},
    "pe":            {"t_max_c": 60.0,  "p_max_bar_20c": 16.0, "rm_mpa": 25.0,
                      "commentaire": "polyéthylène PE80/PE100 (réseaux enterrés)"},
    "epdm":          {"t_max_c": 120.0, "p_max_bar_20c": 16.0, "rm_mpa": 8.0,
                      "commentaire": "élastomère EPDM (joints, eau chaude)"},
    "fkm":           {"t_max_c": 200.0, "p_max_bar_20c": 10.0, "rm_mpa": 12.0,
                      "commentaire": "élastomère FKM (Viton) — hautes températures, carburants"},
    "nbr":           {"t_max_c": 100.0, "p_max_bar_20c": 10.0, "rm_mpa": 10.0,
                      "commentaire": "élastomère NBR (Buna-N) — huiles, carburants"},
    "acier_carbone": {"t_max_c": 400.0, "p_max_bar_20c": 64.0, "rm_mpa": 410.0,
                      "commentaire": "acier de construction type S235 (Rm 360-510 MPa)"},
    "fonte":         {"t_max_c": 300.0, "p_max_bar_20c": 25.0, "rm_mpa": 200.0,
                      "commentaire": "fonte grise GG25"},
    "hastelloy_c":   {"t_max_c": 650.0, "p_max_bar_20c": 64.0, "rm_mpa": 760.0,
                      "commentaire": "alliage Ni-Mo-Cr type C-276 (chimie agressive)"},
    "titane":        {"t_max_c": 350.0, "p_max_bar_20c": 40.0, "rm_mpa": 345.0,
                      "commentaire": "titane grade 2 (eau de mer, chlore, HNO3)"},
}

DENSITES: Dict[str, float] = {
    # kg/m3
    "inox_316l": 8000.0, "inox_304": 8000.0,
    "pvc": 1380.0, "cpvc": 1550.0, "pp": 910.0, "pvdf": 1780.0,
    "ptfe": 2200.0, "pe": 950.0,
    "epdm": 1200.0, "fkm": 1850.0, "nbr": 1000.0,
    "acier_carbone": 7850.0, "fonte": 7200.0,
    "hastelloy_c": 8900.0, "titane": 4500.0,
}


def limites(materiau: str) -> Dict[str, Any]:
    """Limites d'un matériau : T_max (°C), P_max à 20 °C (bar), Rm (MPa), densité."""
    m = normaliser_materiau(materiau)
    lim = dict(LIMITES_MATERIAUX[m])
    lim["materiau"] = m
    lim["densite_kg_m3"] = DENSITES[m]
    return lim


def densite(materiau: str) -> float:
    """Masse volumique (kg/m3) d'un matériau."""
    return DENSITES[normaliser_materiau(materiau)]


# ---------------------------------------------------------------------------
# Poids : tuyaux, tôles, profilés IPE/UPN/HEA (table simplifiée, acier)
# ---------------------------------------------------------------------------

def poids_tuyau(materiau: str, diametre_exterieur_mm: float, epaisseur_mm: float,
                longueur_m: float) -> Dict[str, Any]:
    """Masse (kg) d'un tronçon de tuyau cylindrique.

    diametre_exterieur_mm : diamètre extérieur (mm) ; epaisseur_mm : épaisseur (mm) ;
    longueur_m : longueur (m). Volume = pi/4 * (De^2 - Di^2) * L.
    """
    m = normaliser_materiau(materiau)
    de = float(diametre_exterieur_mm)
    ep = float(epaisseur_mm)
    longueur = float(longueur_m)
    if de <= 0.0 or ep <= 0.0 or longueur <= 0.0:
        raise MateriauxError("diametre_exterieur_mm, epaisseur_mm et longueur_m doivent être > 0")
    if 2.0 * ep >= de:
        raise MateriauxError(f"épaisseur {ep} mm >= De/2 pour De = {de} mm (tuyau plein ?)")
    di = de - 2.0 * ep
    section_m2 = math.pi / 4.0 * ((de / 1000.0) ** 2 - (di / 1000.0) ** 2)
    volume_m3 = section_m2 * longueur
    rho = DENSITES[m]
    return {
        "materiau": m,
        "forme": "tuyau",
        "diametre_exterieur_mm": de,
        "diametre_interieur_mm": di,
        "epaisseur_mm": ep,
        "longueur_m": longueur,
        "section_m2": section_m2,
        "volume_m3": volume_m3,
        "densite_kg_m3": rho,
        "masse_kg": volume_m3 * rho,
    }


def poids_tole(materiau: str, longueur_m: float, largeur_m: float,
               epaisseur_mm: float) -> Dict[str, Any]:
    """Masse (kg) d'une tôle rectangulaire (longueur_m x largeur_m x epaisseur_mm)."""
    m = normaliser_materiau(materiau)
    longueur = float(longueur_m)
    largeur = float(largeur_m)
    ep = float(epaisseur_mm)
    if longueur <= 0.0 or largeur <= 0.0 or ep <= 0.0:
        raise MateriauxError("longueur_m, largeur_m et epaisseur_mm doivent être > 0")
    volume_m3 = longueur * largeur * (ep / 1000.0)
    rho = DENSITES[m]
    return {
        "materiau": m,
        "forme": "tole",
        "longueur_m": longueur,
        "largeur_m": largeur,
        "epaisseur_mm": ep,
        "volume_m3": volume_m3,
        "densite_kg_m3": rho,
        "masse_kg": volume_m3 * rho,
    }


# Masse linéique (kg/m) des profilés acier laminés usuels — table simplifiée
# indicative (catalogues ArcelorMittal / EN 10034) : IPE, HEA, UPN.
PROFILES_MASSE_LINEAIRE_KG_M: Dict[str, float] = {
    "IPE80": 6.0, "IPE100": 8.1, "IPE120": 10.4, "IPE140": 12.9, "IPE160": 15.8,
    "IPE180": 18.8, "IPE200": 22.4, "IPE220": 26.2, "IPE240": 30.7, "IPE270": 36.1,
    "IPE300": 42.2, "IPE330": 49.1, "IPE360": 57.1, "IPE400": 66.3, "IPE450": 77.6,
    "IPE500": 90.7, "IPE550": 105.3, "IPE600": 122.0,
    "HEA100": 16.7, "HEA120": 19.9, "HEA140": 24.7, "HEA160": 30.4, "HEA180": 35.5,
    "HEA200": 42.3, "HEA220": 50.1, "HEA240": 60.3, "HEA260": 68.2, "HEA280": 76.4,
    "HEA300": 88.3, "HEA320": 97.6, "HEA340": 105.0, "HEA360": 112.0, "HEA400": 125.0,
    "HEA450": 140.0, "HEA500": 155.0, "HEA550": 166.0, "HEA600": 178.0,
    "UPN80": 8.6, "UPN100": 10.6, "UPN120": 13.4, "UPN140": 16.4, "UPN160": 18.8,
    "UPN180": 22.0, "UPN200": 25.3, "UPN220": 29.4, "UPN240": 33.2, "UPN260": 37.3,
    "UPN280": 41.8, "UPN300": 46.2, "UPN320": 52.0, "UPN350": 60.6, "UPN380": 67.1,
    "UPN400": 71.8,
}


def normaliser_profil(profil: str) -> str:
    """Normalise un nom de profilé : 'ipe 200' -> 'IPE200'."""
    p = str(profil).strip().upper().replace(" ", "").replace("_", "").replace("-", "")
    if p not in PROFILES_MASSE_LINEAIRE_KG_M:
        raise MateriauxError(
            f"profilé inconnu : {profil!r} (exemples : IPE200, HEA300, UPN100)")
    return p


def masse_lineaire_profile(profil: str) -> float:
    """Masse linéique (kg/m) d'un profilé acier (IPE/HEA/UPN, table simplifiée)."""
    return PROFILES_MASSE_LINEAIRE_KG_M[normaliser_profil(profil)]


def poids(materiau: str, forme: str, dims: Dict[str, Any]) -> Dict[str, Any]:
    """Masse (kg) d'un élément selon sa forme.

    forme "tuyau"   : dims = {diametre_exterieur_mm, epaisseur_mm, longueur_m}
    forme "tole"    : dims = {longueur_m, largeur_m, epaisseur_mm}
    forme "profile" : dims = {profil (ex. "IPE200"), longueur_m}
                      (profilés définis en acier ; masse ramenée à la densité du
                       matériau demandé via le rapport des masses volumiques)
    """
    m = normaliser_materiau(materiau)
    f = _normaliser(forme)
    dims = dict(dims or {})
    try:
        if f == "tuyau":
            return poids_tuyau(m, dims["diametre_exterieur_mm"], dims["epaisseur_mm"],
                               dims["longueur_m"])
        if f == "tole":
            return poids_tole(m, dims["longueur_m"], dims["largeur_m"], dims["epaisseur_mm"])
        if f == "profile":
            profil = normaliser_profil(dims["profil"])
            longueur = float(dims["longueur_m"])
            if longueur <= 0.0:
                raise MateriauxError("longueur_m doit être > 0")
            lineaire = PROFILES_MASSE_LINEAIRE_KG_M[profil]
            facteur = DENSITES[m] / DENSITES["acier_carbone"]
            masse = lineaire * longueur * (facteur if m != "acier_carbone" else 1.0)
            return {
                "materiau": m,
                "forme": "profile",
                "profil": profil,
                "masse_lineaire_kg_m_acier": lineaire,
                "longueur_m": longueur,
                "facteur_densite_vs_acier": facteur,
                "masse_kg": masse,
            }
    except KeyError as e:
        raise MateriauxError(f"cote manquante pour forme {f!r} : {e.args[0]}") from e
    raise MateriauxError(f"forme inconnue : {forme!r} (attendu : tuyau, tole, profile)")


# ---------------------------------------------------------------------------
# Sectionnement tuyauterie : Barlow simplifié
#   epaisseur_min (mm) = P(MPa) * De(mm) / (2 * (Rm/CS + P(MPa)))
# avec P = pression (bar) x 0.1 MPa, De = diamètre extérieur (mm),
# Rm = résistance à la traction (MPa), CS = coefficient de sécurité (> 1).
# ---------------------------------------------------------------------------

# Diamètre extérieur (mm) des diamètres nominaux usuels (ASME B36.10/19).
DN_DE_MM: Dict[str, float] = {
    "10": 17.2, "15": 21.3, "20": 26.9, "25": 33.7, "32": 42.4, "40": 48.3,
    "50": 60.3, "65": 76.1, "80": 88.9, "100": 114.3, "125": 139.7, "150": 168.3,
    "200": 219.1, "250": 273.0, "300": 323.9, "350": 355.6, "400": 406.4,
    "450": 457.0, "500": 508.0,
}

# Épaisseurs (mm) des schedules usuels par DN (ASME B36.19, valeurs usuelles).
SCHEDULES_EPAISSEURS_MM: Dict[str, Dict[str, float]] = {
    "SCH10S": {
        "10": 1.73, "15": 2.11, "20": 2.11, "25": 2.11, "32": 2.41, "40": 2.41,
        "50": 2.77, "65": 3.05, "80": 3.05, "100": 3.05, "125": 3.76, "150": 3.76,
        "200": 4.78, "250": 6.35, "300": 6.35,
    },
    "SCH40": {
        "10": 2.31, "15": 2.77, "20": 3.38, "25": 3.38, "32": 3.56, "40": 3.68,
        "50": 3.91, "65": 5.16, "80": 5.49, "100": 6.02, "125": 6.55, "150": 7.11,
        "200": 8.18, "250": 9.27, "300": 9.53, "350": 9.53, "400": 9.53,
        "450": 9.53, "500": 9.53,
    },
    "SCH80": {
        "10": 3.02, "15": 3.73, "20": 3.91, "25": 4.55, "32": 4.85, "40": 5.08,
        "50": 5.54, "65": 7.62, "80": 8.08, "100": 8.56, "125": 9.53, "150": 11.13,
        "200": 15.09, "250": 12.70, "300": 12.70, "350": 12.70, "400": 12.70,
        "450": 12.70, "500": 12.70,
    },
}

_ORDRE_SCHEDULES = ("SCH10S", "SCH40", "SCH80")

_PALIERS_PN = [(10.0, "PN10"), (16.0, "PN16"), (25.0, "PN25"), (40.0, "PN40"),
               (63.0, "PN63"), (100.0, "PN100")]


def _pn_recommande(pn_bar: float) -> str:
    for seuil, label in _PALIERS_PN:
        if pn_bar <= seuil:
            return label
    return "PN > 100 (hors abaque)"


def epaisseur_tuyau(pn_bar: float, dn: Any, materiau: str, fluide: str = "eau",
                    coef_securite: float = 3.0) -> Dict[str, Any]:
    """Épaisseur minimale d'un tuyau (Barlow simplifié) et schedule/PN recommandés.

    pn_bar        : pression de service (bar)
    dn            : diamètre nominal (ex. 100 ou "DN100")
    materiau      : matériau du tuyau (Rm issue de LIMITES_MATERIAUX)
    fluide        : fluide véhiculé (vérifié dans TABLE_COMPATIBILITE si référencé)
    coef_securite : coefficient de sécurité CS > 1 appliqué sur Rm

    epaisseur_min_mm = P(MPa) * De(mm) / (2 * (Rm/CS + P(MPa)))
    """
    m = normaliser_materiau(materiau)
    dn_key = str(dn).strip().upper().replace("DN", "")
    if dn_key not in DN_DE_MM:
        raise MateriauxError(
            f"DN inconnu : {dn!r} (attendu : {', '.join(sorted(DN_DE_MM, key=int))})")
    pn = float(pn_bar)
    cs = float(coef_securite)
    if pn <= 0.0:
        raise MateriauxError(f"pn_bar doit être > 0 : {pn}")
    if cs <= 1.0:
        raise MateriauxError(f"coef_securite doit être > 1 : {cs}")

    de = DN_DE_MM[dn_key]
    rm = LIMITES_MATERIAUX[m]["rm_mpa"]
    p_mpa = pn * 0.1  # 1 bar = 0.1 MPa
    sigma_adm = rm / cs
    e_min = p_mpa * de / (2.0 * (sigma_adm + p_mpa))  # mm

    dispos = {s: tab[dn_key] for s, tab in SCHEDULES_EPAISSEURS_MM.items() if dn_key in tab}
    schedule, ep_schedule = None, None
    for s in _ORDRE_SCHEDULES:
        ep = dispos.get(s)
        if ep is not None and ep >= e_min - 1e-12:
            schedule, ep_schedule = s, ep
            break
    if schedule is None:
        schedule = "hors schedules usuels (SCH > 80 / XXS à étudier)"
        ep_schedule = max(dispos.values()) if dispos else None

    avertissements: List[str] = []
    lim = LIMITES_MATERIAUX[m]
    if pn > lim["p_max_bar_20c"]:
        avertissements.append(
            f"PN {pn} bar > P_max du matériau à 20 °C ({lim['p_max_bar_20c']} bar)")
    try:
        note_fluide = compatibilite(m, fluide, 100.0, 20.0)["note"]
        if note_fluide in ("C", "D"):
            avertissements.append(
                f"fluide {normaliser_produit(fluide)!r} : note {note_fluide} avec {m} "
                f"— prévoir surépaisseur de corrosion ou autre matériau")
    except MateriauxError:
        avertissements.append(f"fluide {fluide!r} non référencé dans TABLE_COMPATIBILITE")

    return {
        "pn_bar": pn,
        "dn": dn_key,
        "diametre_exterieur_mm": de,
        "materiau": m,
        "fluide": fluide,
        "coef_securite": cs,
        "rm_mpa": rm,
        "sigma_admissible_mpa": sigma_adm,
        "pression_mpa": p_mpa,
        "epaisseur_min_mm": e_min,
        "schedule_recommande": schedule,
        "epaisseur_schedule_mm": ep_schedule,
        "marge_mm": (ep_schedule - e_min) if ep_schedule is not None else None,
        "pn_recommande": _pn_recommande(pn),
        "avertissements": avertissements,
        "formule": "e_min = P*De / (2*(Rm/CS + P)), P en MPa, De en mm",
    }


# ---------------------------------------------------------------------------
# Choix de matériau pour une filière multi-produits
# ---------------------------------------------------------------------------

def parse_filiere(texte: str) -> List[Tuple[str, float, float]]:
    """Parse 'cl2=100=20,h2so4=98=40' -> [('cl2', 100.0, 20.0), ...].

    Format par produit : produit[=conc_pct[=temperature_c]] (défaut 100 %, 20 °C).
    """
    sortie: List[Tuple[str, float, float]] = []
    for bloc in str(texte).split(","):
        bloc = bloc.strip()
        if not bloc:
            continue
        morceaux = [x.strip() for x in bloc.split("=")]
        p = normaliser_produit(morceaux[0])
        conc = float(morceaux[1]) if len(morceaux) > 1 and morceaux[1] else 100.0
        temp = float(morceaux[2]) if len(morceaux) > 2 and morceaux[2] else 20.0
        sortie.append((p, conc, temp))
    if not sortie:
        raise MateriauxError("liste de produits vide (format : 'cl2=100=20,h2so4=98=40')")
    return sortie


def choix_materiau_filiere(produits: List[Any], pression_bar: float) -> Dict[str, Any]:
    """Recommande le meilleur matériau pour une filière multi-produits.

    produits     : liste de (produit, concentration_pct, temperature_c)
                   (ou de chaînes parsées par parse_filiere)
    pression_bar : pression de service (bar)

    Règle déterministe : un matériau est rejeté s'il dépasse ses limites T/P
    ou s'il a la note D pour au moins un produit ; classement ensuite par
    note minimale (pire produit) décroissante, somme des notes décroissante,
    puis ordre de la liste MATERIAUX.
    """
    if not produits:
        raise MateriauxError("liste de produits vide")
    p_bar = float(pression_bar)
    if p_bar <= 0.0:
        raise MateriauxError(f"pression_bar doit être > 0 : {p_bar}")

    analyses: List[Dict[str, Any]] = []
    for item in produits:
        if isinstance(item, str):
            p, conc, temp = parse_filiere(item)[0]
        else:
            p, conc, temp = item
        c = compatibilite("ptfe", p, concentration_pct=conc, temperature_c=temp)  # normalise p
        analyses.append({"produit": c["produit"], "concentration_pct": float(conc),
                         "temperature_c": float(temp)})

    t_max_filiere = max(a["temperature_c"] for a in analyses)
    candidats: List[Dict[str, Any]] = []
    rejetes: List[Dict[str, Any]] = []
    for m in MATERIAUX:
        lim = LIMITES_MATERIAUX[m]
        raisons: List[str] = []
        if t_max_filiere > lim["t_max_c"]:
            raisons.append(f"T filière {t_max_filiere} °C > T_max {m} ({lim['t_max_c']} °C)")
        if p_bar > lim["p_max_bar_20c"]:
            raisons.append(f"P {p_bar} bar > P_max 20 °C de {m} ({lim['p_max_bar_20c']} bar)")
        notes = [compatibilite(m, a["produit"], a["concentration_pct"], a["temperature_c"])["note"]
                 for a in analyses]
        if any(n == "D" for n in notes):
            produits_d = [a["produit"] for a, n in zip(analyses, notes) if n == "D"]
            raisons.append(f"note D (à proscrire) pour : {', '.join(produits_d)}")
        if raisons:
            rejetes.append({"materiau": m, "raisons": raisons})
            continue
        note_min = min(notes, key=lambda n: NOTES[n])
        candidats.append({
            "materiau": m,
            "note_minimale": note_min,
            "score_min": NOTES[note_min],
            "score_somme": sum(NOTES[n] for n in notes),
            "notes_par_produit": {a["produit"]: n for a, n in zip(analyses, notes)},
        })

    candidats.sort(key=lambda c: (-c["score_min"], -c["score_somme"],
                                  MATERIAUX.index(c["materiau"])))
    reco = candidats[0] if candidats else None
    justification = []
    if reco is not None:
        justification.append(
            f"{reco['materiau']} : meilleure note minimale ({reco['note_minimale']}) "
            f"sur les {len(analyses)} produit(s), limites T/P respectées")
        for c in candidats[1:3]:
            justification.append(
                f"alternative : {c['materiau']} (note min {c['note_minimale']})")
    else:
        justification.append("aucun matériau ne convient dans les limites T/P et la table de compatibilité")

    return {
        "materiau_recommande": reco["materiau"] if reco else None,
        "note_minimale": reco["note_minimale"] if reco else None,
        "pression_bar": p_bar,
        "produits": analyses,
        "classement": candidats,
        "materiaux_rejetes": rejetes,
        "justification": justification,
        "avertissement": "recommandation préliminaire basée sur des données indicatives — "
                          "valider avec les fiches fournisseurs et les normes applicables",
    }
