"""
GMAO & contrats d'exploitation (chantier C40, lot 9x) — 100 % local, stdlib.

Quatre blocs déterministes, pensés pour un délégataire (Sogedo, SAUR, Veolia,
Suez...) qui doit suivre son contrat d'exploitation :

1. ``inventaire_equipements`` : inventaire structuré des équipements d'un site
   (GMAO) avec statistiques par type / criticité et alertes de renouvellement.
2. ``ot_suivi`` : suivi des ordres de travail (OT) — validation des champs selon
   le schéma GMAO du domaine maintenance (lot 9, C25), statistiques, fiabilité
   (MTBF/MTTR/disponibilité via ``maintenance.mtbf_mttr``) et échéancier
   préventif (via ``maintenance.plan_preventif``).
3. ``sla_indicateurs`` : indicateurs de performance d'un SLA (disponibilité,
   délais d'intervention/résolution) et calcul des pénalités contractuelles.
4. ``rpqs`` : indicateurs du Rapport Public sur la Qualité du Service — ILP
   (indice de perte linéaire, m³/j/km), ILV, rendement et taux de
   renouvellement du réseau.

Données majoritairement **déclaratives** (saisies GMAO, clauses du contrat signé,
chiffres annuels du délégataire) : niveaux de confiance 1–2 uniquement.
Aucun appel LLM dans les calculs métier ; unités explicites dans les signatures
et les docstrings ; chaque résultat est un dict JSON-sérialisable avec les clés
``unites`` et ``sources``.

Compatibilité : Python 3.12+.
"""

import calendar
import json
from datetime import date, datetime
from typing import Any, Dict, List, Optional

from hermes_local.espaces import maintenance as _maint

__all__ = [
    "ContratsError",
    "TYPES_EQUIPEMENT",
    "CRITICITES",
    "STATUTS_OT",
    "TYPES_OT",
    "CLASSES_ILP",
    "CLASSES_RENOUVELLEMENT",
    "inventaire_equipements",
    "inventaire_equipements_json",
    "ot_suivi",
    "ot_suivi_json",
    "sla_indicateurs",
    "sla_indicateurs_json",
    "rpqs",
    "rpqs_json",
]


class ContratsError(Exception):
    """Erreur de saisie/calcul du domaine contrats & GMAO (données invalides...)."""


# ---------------------------------------------------------------------------
# Tables embarquées (données déclaratives usuelles, indicatives)
# ---------------------------------------------------------------------------

TYPES_EQUIPEMENT: tuple = (
    "pompe", "agitateur", "sonde", "vanne", "tuyauterie",
    "reservoir", "coffret_electrique", "automate", "autre",
)

# A = critique (arrêt production / sécurité), B = important, C = secondaire
CRITICITES: Dict[str, str] = {
    "A": "critique (arrêt production ou sécurité)",
    "B": "important",
    "C": "secondaire",
}

STATUTS_OT: tuple = ("ouvert", "en_cours", "cloturé")
TYPES_OT: tuple = ("préventif", "correctif")

# Classes indicatives de l'ILP (m³/j/km) — le classement réglementaire
# (arrêté du 29/06/2007, indicateur P106.3) s'appuie sur la densité de
# branchements ; ces classes simplifiées restent indicatives.
CLASSES_ILP: tuple = (
    (1.5, "excellent"),   # ILP < 1.5 m³/j/km
    (3.0, "bon"),         # 1.5 <= ILP < 3
    (7.0, "moyen"),       # 3 <= ILP < 7
    (float("inf"), "mauvais"),
)

# Classes indicatives du taux de renouvellement du réseau (%/an) :
# objectif usuel ~1 %/an (renouvellement complet en ~100 ans).
CLASSES_RENOUVELLEMENT: tuple = (
    (0.5, "faible"),      # < 0.5 %/an
    (1.0, "moyen"),       # 0.5 <= taux < 1 %/an
    (float("inf"), "satisfaisant"),  # >= 1 %/an
)

_SOURCE_RPQS: List[str] = [
    "Arrêté du 29 juin 2007 modifié relatif au rapport annuel sur le prix et la "
    "qualité du service public (RPQS) de l'eau potable",
    "Décret n° 2012-97 du 27 janvier 2012 — indicateurs SISPEA (P105.3 rendement, "
    "P106.3 indice de perte linéaire)",
    "Guide ASTEE « Évaluer et maîtriser les pertes des réseaux d'eau potable » "
    "(classes indicatives de l'ILP)",
]
_SOURCE_GMAO: List[str] = [
    "Données déclaratives GMAO du site (inventaire et ordres de travail saisis)",
    "Schéma des champs d'OT : hermes_local.espaces.maintenance.structure_gmao "
    "(lot 9, chantier C25)",
]
_SOURCE_SLA: List[str] = [
    "Clauses du contrat d'exploitation signé (délégation de service public "
    "eau/assainissement) : valeurs contractuelles à renseigner telles quelles",
    "Pratique usuelle des contrats de délégation : garantie de disponibilité, "
    "délais G1/G2, pénalités de retard et plafond annuel",
]


# ---------------------------------------------------------------------------
# Utilitaires internes
# ---------------------------------------------------------------------------

def _parse_date(valeur: Any, champ: str) -> date:
    """Parse une date AAAA-MM-JJ (str ou date) ; lève ContratsError sinon."""
    if isinstance(valeur, date):
        return valeur
    try:
        return date.fromisoformat(str(valeur).strip())
    except (ValueError, TypeError) as e:
        raise ContratsError(f"{champ} : date AAAA-MM-JJ invalide ({valeur!r})") from e


def _date_reference(date_reference: str = "") -> date:
    """Date de référence (AAAA-MM-JJ) ; aujourd'hui par défaut."""
    if not date_reference:
        return datetime.now().date()
    return _parse_date(date_reference, "date_reference")


def _norm_enum(valeur: Any, allowed: tuple, champ: str,
               alias: Optional[Dict[str, str]] = None) -> str:
    """Normalise une valeur d'énumération (casse/accents/espaces ignorés)."""
    def _norm(s: Any) -> str:
        return (str(s or "").strip().lower()
                .replace("é", "e").replace("è", "e").replace("ê", "e")
                .replace("ô", "o").replace(" ", "_"))
    v = _norm(valeur)
    if alias:
        v = _norm(alias.get(v, v))
    for a in allowed:  # renvoie la forme canonique de `allowed`
        if _norm(a) == v:
            return a
    raise ContratsError(
        f"{champ} : {valeur!r} invalide (attendu : {', '.join(allowed)})")


def _parse_json(txt: str, attendu: str, champ: str) -> Any:
    """Parse une chaîne JSON (objet ou liste) ; lève ContratsError sinon."""
    if not txt or not str(txt).strip():
        raise ContratsError(f"{champ} : chaîne JSON vide requise ({attendu})")
    try:
        return json.loads(str(txt))
    except json.JSONDecodeError as e:
        raise ContratsError(f"{champ} : JSON invalide ({e})") from e


def _parse_json_list(txt: str, champ: str) -> List[Dict[str, Any]]:
    data = _parse_json(txt, "liste d'objets", champ)
    if not isinstance(data, list) or not data:
        raise ContratsError(f"{champ} : liste JSON non vide d'objets requise")
    for i, item in enumerate(data):
        if not isinstance(item, dict):
            raise ContratsError(f"{champ}[{i}] : objet JSON requis")
    return data


def _parse_json_dict(txt: str, champ: str) -> Dict[str, Any]:
    data = _parse_json(txt, "objet", champ)
    if not isinstance(data, dict) or not data:
        raise ContratsError(f"{champ} : objet JSON non vide requis")
    return data


def _nombre(valeur: Any, champ: str, mini: Optional[float] = None,
             maxi: Optional[float] = None, defaut: Optional[float] = None) -> float:
    """Valide/convertit un nombre ; lève ContratsError hors bornes."""
    if valeur is None or valeur == "":
        if defaut is not None:
            return float(defaut)
        raise ContratsError(f"{champ} : valeur numérique requise")
    try:
        v = float(valeur)
    except (TypeError, ValueError) as e:
        raise ContratsError(f"{champ} : valeur numérique invalide ({valeur!r})") from e
    if mini is not None and v < mini:
        raise ContratsError(f"{champ} : {v} < minimum {mini}")
    if maxi is not None and v > maxi:
        raise ContratsError(f"{champ} : {v} > maximum {maxi}")
    return v


def _classe(valeur: float, table: tuple) -> str:
    """Classe d'une valeur dans une table de seuils (seuil_exclusif, libellé)."""
    for seuil, libelle in table:
        if valeur < seuil:
            return libelle
    return table[-1][1]


# ---------------------------------------------------------------------------
# 1. Inventaire des équipements (GMAO)
# ---------------------------------------------------------------------------

def inventaire_equipements(equipements: List[Dict[str, Any]],
                           date_reference: str = "") -> Dict[str, Any]:
    """
    Inventaire structuré des équipements d'un site et statistiques.

    - equipements : liste de dicts ; champs :
        - ``id`` (str, requis, unique) — identifiant GMAO ;
        - ``designation`` (str, défaut = id) ;
        - ``type`` (enum TYPES_EQUIPEMENT, défaut "autre") ;
        - ``atelier`` (str, défaut "") — ex. "STEP-Ligne 1" ;
        - ``criticite`` ("A"/"B"/"C", défaut "C") ;
        - ``en_service`` (bool, défaut True) ;
        - ``date_mise_en_service`` (AAAA-MM-JJ, optionnel) ;
        - ``duree_vie_prevue_ans`` (float, optionnel) ;
        - ``fournisseur`` / ``modele`` / ``numero_serie`` (optionnels).
    - date_reference : AAAA-MM-JJ pour le calcul des âges (défaut : aujourd'hui).

    Retourne les équipements normalisés (avec ``age_ans`` et
    ``alerte_renouvellement``) et des statistiques (par type, par criticité,
    hors service, à renouveler).
    """
    if not isinstance(equipements, list) or not equipements:
        raise ContratsError("equipements : liste non vide de dicts requise")
    ref = _date_reference(date_reference)
    vus: set = set()
    normalises: List[Dict[str, Any]] = []
    for i, eq in enumerate(equipements):
        if not isinstance(eq, dict):
            raise ContratsError(f"equipements[{i}] : objet requis")
        eid = str(eq.get("id") or "").strip()
        if not eid:
            raise ContratsError(f"equipements[{i}] : champ 'id' requis (non vide)")
        if eid in vus:
            raise ContratsError(f"equipements[{i}] : id en double : {eid!r}")
        vus.add(eid)
        type_eq = _norm_enum(eq.get("type") or "autre", TYPES_EQUIPEMENT,
                             f"equipements[{i}].type")
        criticite = _norm_enum(eq.get("criticite") or "C", tuple(CRITICITES),
                               f"equipements[{i}].criticite").upper()
        en_service = bool(eq.get("en_service", True))
        age_ans: Optional[float] = None
        date_mes = eq.get("date_mise_en_service")
        if date_mes:
            age_ans = round((ref - _parse_date(date_mes, f"equipements[{i}].date_mise_en_service")).days / 365.25, 2)
        duree_vie = eq.get("duree_vie_prevue_ans")
        duree_vie = _nombre(duree_vie, f"equipements[{i}].duree_vie_prevue_ans", mini=0.0) if duree_vie not in (None, "") else None
        alerte = bool(en_service and duree_vie is not None and age_ans is not None
                      and age_ans >= duree_vie)
        normalises.append({
            "id": eid,
            "designation": str(eq.get("designation") or eid).strip(),
            "type": type_eq,
            "atelier": str(eq.get("atelier") or "").strip(),
            "criticite": criticite,
            "criticite_libelle": CRITICITES[criticite],
            "en_service": en_service,
            "date_mise_en_service": str(date_mes).strip() if date_mes else None,
            "duree_vie_prevue_ans": duree_vie,
            "age_ans": age_ans,
            "alerte_renouvellement": alerte,
            "fournisseur": str(eq.get("fournisseur") or "").strip() or None,
            "modele": str(eq.get("modele") or "").strip() or None,
            "numero_serie": str(eq.get("numero_serie") or "").strip() or None,
        })

    par_type: Dict[str, int] = {t: 0 for t in TYPES_EQUIPEMENT}
    par_criticite: Dict[str, int] = {c: 0 for c in CRITICITES}
    ages = [e["age_ans"] for e in normalises if e["age_ans"] is not None]
    a_renouveler = [e["id"] for e in normalises if e["alerte_renouvellement"]]
    for e in normalises:
        par_type[e["type"]] += 1
        par_criticite[e["criticite"]] += 1
    return {
        "date_reference": ref.isoformat(),
        "nb_equipements": len(normalises),
        "equipements": normalises,
        "stats": {
            "nb_en_service": sum(1 for e in normalises if e["en_service"]),
            "nb_hors_service": sum(1 for e in normalises if not e["en_service"]),
            "par_type": par_type,
            "par_criticite": par_criticite,
            "age_moyen_ans": round(sum(ages) / len(ages), 2) if ages else None,
            "nb_a_renouveler": len(a_renouveler),
            "ids_a_renouveler": a_renouveler,
        },
        "unites": {"age_ans": "an", "age_moyen_ans": "an", "duree_vie_prevue_ans": "an"},
        "sources": _SOURCE_GMAO + ["Données déclaratives d'inventaire GMAO du site"],
    }


def inventaire_equipements_json(equipements_json: str, date_reference: str = "") -> Dict[str, Any]:
    """Variante JSON de ``inventaire_equipements`` (liste d'objets en chaîne)."""
    return inventaire_equipements(_parse_json_list(equipements_json, "equipements_json"),
                                  date_reference=date_reference)


# ---------------------------------------------------------------------------
# 2. Suivi des ordres de travail (OT)
# ---------------------------------------------------------------------------

_ALIAS_STATUT = {"cloture": "cloturé", "cloturee": "cloturé", "en_cours": "en_cours"}
_ALIAS_TYPE = {"curatif": "correctif", "preventif": "préventif"}


def ot_suivi(ots: List[Dict[str, Any]],
             date_reference: str = "",
             periode_h: float = 8760.0,
             delai_intervention_max_h: Optional[float] = None,
             delai_resolution_max_h: Optional[float] = None,
             age_max_ot_ouvert_j: float = 30.0,
             plan: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """
    Suivi des ordres de travail (OT) d'un site.

    - ots : liste de dicts conformes au schéma GMAO
      (``maintenance.structure_gmao``) : champs requis ``numero_ot``,
      ``equipement``, ``type`` (préventif/correctif), ``date_ouverture``,
      ``symptomes``, ``temps_h``, ``cout_eur``, ``statut``
      (ouvert/en_cours/cloturé) ; optionnels : ``date_cloture``,
      ``delai_intervention_h``, ``delai_resolution_h``, ``causes``,
      ``remèdes``, ``pieces``.
    - date_reference : AAAA-MM-JJ pour l'âge des OT ouverts (défaut : aujourd'hui).
    - periode_h : durée de la période d'observation (h) pour le MTBF/MTTR
      (défaut 8760 h = 1 an).
    - delai_intervention_max_h / delai_resolution_max_h : seuils de retard (h),
      optionnels — si renseignés, calcule le taux de respect des délais.
    - age_max_ot_ouvert_j : âge max d'un OT non clôturé avant alerte (jours).
    - plan : dict optionnel ``{"equipement", "duree_h", "composants": [...]}``
      pour un échéancier de maintenance préventive (réutilise
      ``maintenance.plan_preventif``) ; ``duree_h`` (défaut = periode_h) est
      appliqué comme ``duree_vie_h`` par défaut de chaque composant, chaque
      composant pouvant définir son propre ``duree_vie_h``.

    Retourne les OT normalisés (avec âge et indicateurs de retard) et les
    statistiques : par statut/type, taux de clôture, coûts, fiabilité
    (MTBF/MTTR/disponibilité des OT correctifs via ``maintenance.mtbf_mttr``),
    respect des délais, OT en retard / expirés, échéancier préventif.
    """
    if not isinstance(ots, list) or not ots:
        raise ContratsError("ots : liste non vide de dicts requise")
    ref = _date_reference(date_reference)
    periode_h = _nombre(periode_h, "periode_h", mini=0.0, defaut=8760.0)
    age_max_ot_ouvert_j = _nombre(age_max_ot_ouvert_j, "age_max_ot_ouvert_j", mini=0.0, defaut=30.0)

    # Schéma des champs d'OT issu du domaine maintenance (lot 9, C25)
    champs = _maint.structure_gmao("REFERENCE")["champs"]
    requis = [c["nom"] for c in champs if c.get("requis")]
    enums = {c["nom"]: c.get("valeurs") for c in champs if c.get("valeurs")}

    vus: set = set()
    normalises: List[Dict[str, Any]] = []
    for i, ot in enumerate(ots):
        if not isinstance(ot, dict):
            raise ContratsError(f"ots[{i}] : objet requis")
        for champ in requis:
            if ot.get(champ) in (None, ""):
                raise ContratsError(f"ots[{i}] : champ requis '{champ}' manquant")
        num = str(ot["numero_ot"]).strip()
        if num in vus:
            raise ContratsError(f"ots[{i}] : numero_ot en double : {num!r}")
        vus.add(num)
        type_ot = _norm_enum(ot["type"], TYPES_OT, f"ots[{i}].type", _ALIAS_TYPE)
        statut = _norm_enum(ot["statut"], STATUTS_OT, f"ots[{i}].statut", _ALIAS_STATUT)
        d_ouv = _parse_date(ot["date_ouverture"], f"ots[{i}].date_ouverture")
        d_clo = _parse_date(ot["date_cloture"], f"ots[{i}].date_cloture") if ot.get("date_cloture") else None
        temps_h = _nombre(ot["temps_h"], f"ots[{i}].temps_h", mini=0.0)
        cout_eur = _nombre(ot["cout_eur"], f"ots[{i}].cout_eur", mini=0.0)
        d_int = ot.get("delai_intervention_h")
        d_int = _nombre(d_int, f"ots[{i}].delai_intervention_h", mini=0.0) if d_int not in (None, "") else None
        d_res = ot.get("delai_resolution_h")
        d_res = _nombre(d_res, f"ots[{i}].delai_resolution_h", mini=0.0) if d_res not in (None, "") else None
        age_j = (ref - d_ouv).days if statut != "cloturé" else None
        retard_int = bool(delai_intervention_max_h is not None and d_int is not None and d_int > delai_intervention_max_h)
        retard_res = bool(delai_resolution_max_h is not None and d_res is not None and d_res > delai_resolution_max_h)
        normalises.append({
            "numero_ot": num,
            "equipement": str(ot["equipement"]).strip(),
            "type": type_ot,
            "statut": statut,
            "date_ouverture": d_ouv.isoformat(),
            "date_cloture": d_clo.isoformat() if d_clo else None,
            "symptomes": list(ot.get("symptomes") or []),
            "causes": list(ot.get("causes") or []),
            "remèdes": list(ot.get("remèdes") or []),
            "pieces": list(ot.get("pieces") or []),
            "temps_h": temps_h,
            "cout_eur": cout_eur,
            "delai_intervention_h": d_int,
            "delai_resolution_h": d_res,
            "age_ouvert_j": age_j,
            "en_retard_intervention": retard_int,
            "en_retard_resolution": retard_res,
            "expire": bool(age_j is not None and age_j > age_max_ot_ouvert_j),
        })

    # Statistiques
    par_statut = {s: 0 for s in STATUTS_OT}
    par_type = {t: 0 for t in TYPES_OT}
    for ot in normalises:
        par_statut[ot["statut"]] += 1
        par_type[ot["type"]] += 1
    nb_clotures = par_statut["cloturé"]
    backlog = par_statut["ouvert"] + par_statut["en_cours"]

    # Fiabilité depuis les OT correctifs (réutilise maintenance.mtbf_mttr)
    correctifs = [ot for ot in normalises if ot["type"] == "correctif"]
    fiabilite: Optional[Dict[str, Any]] = None
    if correctifs:
        fiabilite = _maint.mtbf_mttr(
            temps_fonctionnement_h=periode_h,
            nb_pannes=len(correctifs),
            temps_reparation_total_h=sum(ot["temps_h"] for ot in correctifs),
        )

    # Respect des délais
    base_int = [ot for ot in normalises if ot["delai_intervention_h"] is not None]
    base_res = [ot for ot in normalises if ot["delai_resolution_h"] is not None]
    taux_int = (round(100.0 * sum(1 for ot in base_int if not ot["en_retard_intervention"]) / len(base_int), 4)
                if base_int else None)
    taux_res = (round(100.0 * sum(1 for ot in base_res if not ot["en_retard_resolution"]) / len(base_res), 4)
                if base_res else None)

    ots_en_retard = [
        {"numero_ot": ot["numero_ot"],
         "motifs": (["delai_intervention"] if ot["en_retard_intervention"] else [])
                   + (["delai_resolution"] if ot["en_retard_resolution"] else [])}
        for ot in normalises if ot["en_retard_intervention"] or ot["en_retard_resolution"]
    ]
    ots_expires = [ot["numero_ot"] for ot in normalises if ot["expire"]]

    # Échéancier préventif (réutilise maintenance.plan_preventif)
    echeancier: Optional[Dict[str, Any]] = None
    if plan:
        if not isinstance(plan, dict) or not plan.get("equipement") or not plan.get("composants"):
            raise ContratsError("plan : dict {'equipement', 'duree_h', 'composants'} requis")
        duree_h = _nombre(plan.get("duree_h"), "plan.duree_h", mini=0.0, defaut=periode_h)
        composants: List[Dict[str, Any]] = []
        for j, c in enumerate(plan["composants"]):
            if not isinstance(c, dict):
                raise ContratsError(f"plan.composants[{j}] : objet requis")
            cc = dict(c)
            cc.setdefault("duree_vie_h", duree_h)
            composants.append(cc)
        echeancier = _maint.plan_preventif(
            equipement=str(plan["equipement"]),
            composants=composants,
        )

    return {
        "date_reference": ref.isoformat(),
        "periode_h": periode_h,
        "nb_ots": len(normalises),
        "ots": normalises,
        "stats": {
            "par_statut": par_statut,
            "par_type": par_type,
            "backlog_ots_ouverts": backlog,
            "taux_cloture_pct": round(100.0 * nb_clotures / len(normalises), 4),
            "temps_total_h": round(sum(ot["temps_h"] for ot in normalises), 6),
            "cout_total_eur": round(sum(ot["cout_eur"] for ot in normalises), 6),
            "fiabilite_correctifs": fiabilite,
            "taux_respect_delai_intervention_pct": taux_int,
            "taux_respect_delai_resolution_pct": taux_res,
            "delai_intervention_moyen_h": (round(sum(ot["delai_intervention_h"] for ot in base_int) / len(base_int), 6)
                                            if base_int else None),
            "delai_resolution_moyen_h": (round(sum(ot["delai_resolution_h"] for ot in base_res) / len(base_res), 6)
                                          if base_res else None),
        },
        "ots_en_retard": ots_en_retard,
        "ots_expires": ots_expires,
        "echeancier_preventif": echeancier,
        "unites": {
            "periode_h": "h", "temps_h": "h", "temps_total_h": "h",
            "cout_eur": "EUR", "cout_total_eur": "EUR",
            "delai_intervention_h": "h", "delai_resolution_h": "h",
            "delai_intervention_moyen_h": "h", "delai_resolution_moyen_h": "h",
            "age_ouvert_j": "j", "taux_cloture_pct": "%",
            "taux_respect_delai_intervention_pct": "%",
            "taux_respect_delai_resolution_pct": "%",
        },
        "sources": _SOURCE_GMAO,
    }


def ot_suivi_json(ots_json: str,
                  date_reference: str = "",
                  periode_h: float = 8760.0,
                  delai_intervention_max_h: Optional[float] = None,
                  delai_resolution_max_h: Optional[float] = None,
                  age_max_ot_ouvert_j: float = 30.0,
                  plan_json: str = "") -> Dict[str, Any]:
    """Variante JSON de ``ot_suivi`` (OT en chaîne JSON, plan préventif optionnel)."""
    plan = _parse_json_dict(plan_json, "plan_json") if plan_json else None
    return ot_suivi(_parse_json_list(ots_json, "ots_json"),
                    date_reference=date_reference,
                    periode_h=periode_h,
                    delai_intervention_max_h=delai_intervention_max_h,
                    delai_resolution_max_h=delai_resolution_max_h,
                    age_max_ot_ouvert_j=age_max_ot_ouvert_j,
                    plan=plan)


# ---------------------------------------------------------------------------
# 3. SLA : indicateurs de performance et pénalités
# ---------------------------------------------------------------------------

def sla_indicateurs(contrat: Dict[str, Any], mesures: Dict[str, Any]) -> Dict[str, Any]:
    """
    Indicateurs de performance d'un SLA et pénalités contractuelles.

    - contrat : dict des clauses garanties :
        - ``objet`` (str, requis), ``prestataire`` (str, requis) ;
        - ``disponibilite_garantie_pct`` (float 0-100, requis) ;
        - ``delai_intervention_max_h`` (> 0, requis) ;
        - ``delai_resolution_max_h`` (> 0, requis) ;
        - ``penalite_disponibilite_eur_par_pct`` (>= 0, défaut 0) :
          pénalité par point de disponibilité (%) sous la garantie ;
        - ``penalite_retard_intervention_eur`` (>= 0, défaut 0) ;
        - ``penalite_retard_resolution_eur`` (>= 0, défaut 0) ;
        - ``plafond_penalites_eur`` (>= 0, optionnel) : plafond annuel.
    - mesures : dict de la période :
        - ``disponibilite_mesuree_pct`` (0-100, requis) ;
        - ``interventions`` (liste optionnelle de dicts
          ``{"delai_intervention_h", "delai_resolution_h"}``) — sinon compteurs
          ``nb_interventions``, ``nb_retards_intervention``,
          ``nb_retards_resolution`` et moyennes optionnelles
          ``delai_moyen_intervention_h``, ``delai_moyen_resolution_h``.

    Retourne la conformité par indicateur, le détail des pénalités
    (brut, plafond, total) et les alertes.
    """
    if not isinstance(contrat, dict) or not contrat:
        raise ContratsError("contrat : objet requis")
    if not isinstance(mesures, dict) or not mesures:
        raise ContratsError("mesures : objet requis")
    for champ in ("objet", "prestataire"):
        if not str(contrat.get(champ) or "").strip():
            raise ContratsError(f"contrat.{champ} : requis (non vide)")
    dispo_garantie = _nombre(contrat.get("disponibilite_garantie_pct"),
                             "contrat.disponibilite_garantie_pct", mini=0.0, maxi=100.0)
    delai_int_max = _nombre(contrat.get("delai_intervention_max_h"),
                            "contrat.delai_intervention_max_h", mini=0.0)
    if delai_int_max <= 0:
        raise ContratsError("contrat.delai_intervention_max_h : > 0 requis")
    delai_res_max = _nombre(contrat.get("delai_resolution_max_h"),
                            "contrat.delai_resolution_max_h", mini=0.0)
    if delai_res_max <= 0:
        raise ContratsError("contrat.delai_resolution_max_h : > 0 requis")
    pen_pct = _nombre(contrat.get("penalite_disponibilite_eur_par_pct"),
                      "contrat.penalite_disponibilite_eur_par_pct", mini=0.0, defaut=0.0)
    pen_int = _nombre(contrat.get("penalite_retard_intervention_eur"),
                      "contrat.penalite_retard_intervention_eur", mini=0.0, defaut=0.0)
    pen_res = _nombre(contrat.get("penalite_retard_resolution_eur"),
                      "contrat.penalite_retard_resolution_eur", mini=0.0, defaut=0.0)
    plafond = contrat.get("plafond_penalites_eur")
    plafond = _nombre(plafond, "contrat.plafond_penalites_eur", mini=0.0) if plafond not in (None, "") else None

    dispo_mesuree = _nombre(mesures.get("disponibilite_mesuree_pct"),
                            "mesures.disponibilite_mesuree_pct", mini=0.0, maxi=100.0)

    # Interventions : liste détaillée ou compteurs
    interventions = mesures.get("interventions")
    if interventions is not None:
        if not isinstance(interventions, list):
            raise ContratsError("mesures.interventions : liste requise")
        nb_int = len(interventions)
        retards_int = retards_res = 0
        d_int = d_res = 0.0
        for j, iv in enumerate(interventions):
            if not isinstance(iv, dict):
                raise ContratsError(f"mesures.interventions[{j}] : objet requis")
            di = _nombre(iv.get("delai_intervention_h"), f"interventions[{j}].delai_intervention_h", mini=0.0)
            dr = _nombre(iv.get("delai_resolution_h"), f"interventions[{j}].delai_resolution_h", mini=0.0)
            d_int += di
            d_res += dr
            if di > delai_int_max:
                retards_int += 1
            if dr > delai_res_max:
                retards_res += 1
        delai_moy_int = d_int / nb_int if nb_int else None
        delai_moy_res = d_res / nb_int if nb_int else None
    else:
        nb_int = int(_nombre(mesures.get("nb_interventions"), "mesures.nb_interventions", mini=0.0, defaut=0.0))
        retards_int = int(_nombre(mesures.get("nb_retards_intervention"), "mesures.nb_retards_intervention", mini=0.0, defaut=0.0))
        retards_res = int(_nombre(mesures.get("nb_retards_resolution"), "mesures.nb_retards_resolution", mini=0.0, defaut=0.0))
        if retards_int > nb_int or retards_res > nb_int:
            raise ContratsError("mesures : nb_retards_* > nb_interventions")
        delai_moy_int = mesures.get("delai_moyen_intervention_h")
        delai_moy_int = _nombre(delai_moy_int, "mesures.delai_moyen_intervention_h", mini=0.0) if delai_moy_int not in (None, "") else None
        delai_moy_res = mesures.get("delai_moyen_resolution_h")
        delai_moy_res = _nombre(delai_moy_res, "mesures.delai_moyen_resolution_h", mini=0.0) if delai_moy_res not in (None, "") else None

    # Conformité par indicateur
    ecart_dispo = round(dispo_garantie - dispo_mesuree, 6)
    conformites = [
        {"indicateur": "disponibilite", "cible_pct": dispo_garantie,
         "mesure_pct": dispo_mesuree, "ecart_pct": ecart_dispo,
         "conforme": ecart_dispo <= 0},
        {"indicateur": "delai_moyen_intervention", "cible_h": delai_int_max,
         "mesure_h": delai_moy_int,
         "ecart_h": (round(delai_moy_int - delai_int_max, 6) if delai_moy_int is not None else None),
         "conforme": delai_moy_int is None or delai_moy_int <= delai_int_max},
        {"indicateur": "delai_moyen_resolution", "cible_h": delai_res_max,
         "mesure_h": delai_moy_res,
         "ecart_h": (round(delai_moy_res - delai_res_max, 6) if delai_moy_res is not None else None),
         "conforme": delai_moy_res is None or delai_moy_res <= delai_res_max},
        {"indicateur": "nb_retards_intervention", "cible": 0, "mesure": retards_int,
         "conforme": retards_int == 0},
        {"indicateur": "nb_retards_resolution", "cible": 0, "mesure": retards_res,
         "conforme": retards_res == 0},
    ]

    # Pénalités
    pen_dispo = round(max(0.0, ecart_dispo) * pen_pct, 6)
    pen_retards = round(retards_int * pen_int + retards_res * pen_res, 6)
    total_brut = round(pen_dispo + pen_retards, 6)
    total = min(total_brut, plafond) if plafond is not None else total_brut

    alertes: List[str] = []
    if ecart_dispo > 0:
        alertes.append(f"disponibilité {dispo_mesuree} % < garantie {dispo_garantie} % "
                       f"(écart {round(ecart_dispo, 4)} point(s))")
    if retards_int:
        alertes.append(f"{retards_int} intervention(s) au-delà de {delai_int_max} h")
    if retards_res:
        alertes.append(f"{retards_res} résolution(s) au-delà de {delai_res_max} h")

    return {
        "contrat": {
            "objet": str(contrat["objet"]).strip(),
            "prestataire": str(contrat["prestataire"]).strip(),
            "disponibilite_garantie_pct": dispo_garantie,
            "delai_intervention_max_h": delai_int_max,
            "delai_resolution_max_h": delai_res_max,
            "penalite_disponibilite_eur_par_pct": pen_pct,
            "penalite_retard_intervention_eur": pen_int,
            "penalite_retard_resolution_eur": pen_res,
            "plafond_penalites_eur": plafond,
        },
        "mesures": {
            "disponibilite_mesuree_pct": dispo_mesuree,
            "nb_interventions": nb_int,
            "nb_retards_intervention": retards_int,
            "nb_retards_resolution": retards_res,
            "delai_moyen_intervention_h": (round(delai_moy_int, 6) if delai_moy_int is not None else None),
            "delai_moyen_resolution_h": (round(delai_moy_res, 6) if delai_moy_res is not None else None),
        },
        "conformites": conformites,
        "conforme": all(c["conforme"] for c in conformites),
        "penalites": {
            "penalite_disponibilite_eur": pen_dispo,
            "penalite_retards_eur": pen_retards,
            "total_brut_eur": total_brut,
            "plafond_eur": plafond,
            "plafond_applique": bool(plafond is not None and total_brut > plafond),
            "total_eur": round(total, 6),
        },
        "alertes": alertes,
        "unites": {
            "disponibilite_garantie_pct": "%", "disponibilite_mesuree_pct": "%",
            "ecart_pct": "point %", "delai_intervention_max_h": "h",
            "delai_resolution_max_h": "h", "delai_moyen_intervention_h": "h",
            "delai_moyen_resolution_h": "h", "*_eur": "EUR",
        },
        "sources": _SOURCE_SLA,
    }


def sla_indicateurs_json(contrat_json: str, mesures_json: str) -> Dict[str, Any]:
    """Variante JSON de ``sla_indicateurs`` (contrat et mesures en chaînes JSON)."""
    return sla_indicateurs(_parse_json_dict(contrat_json, "contrat_json"),
                           _parse_json_dict(mesures_json, "mesures_json"))


# ---------------------------------------------------------------------------
# 4. RPQS : ILP, ILV, rendement, taux de renouvellement du réseau
# ---------------------------------------------------------------------------

def rpqs(donnees: Dict[str, Any], annee: int = 2024) -> Dict[str, Any]:
    """
    Indicateurs RPQS d'un réseau d'eau potable pour une année.

    - donnees : dict des volumes annuels (m³) et du linéaire :
        - ``volume_mis_en_distribution_m3`` (> 0, requis, importations comprises) ;
        - ``volume_consomme_autorise_m3`` (>= 0, requis) ;
        - ``volume_exporte_m3`` (>= 0, défaut 0) ;
        - ``volume_service_m3`` (>= 0, défaut 0 : fontaines, purges...) ;
        - ``longueur_reseau_km`` (> 0, requis, hors branchements) ;
        - ``lineaire_renouvele_m`` (>= 0, requis, sur l'année) ;
        - ``nb_fuites_reparees`` (>= 0, optionnel).
    - annee : année du bilan (int) — 366 jours si bissextile, sinon 365.

    Formules (déterministes) :
        pertes (m³/an) = VMD − VCA − Vexporté − Vservice
        ILP (m³/j/km)  = pertes / (longueur_km × jours_annee)
        ILV (%)        = pertes / VMD × 100
        rendement (%)  = 100 − ILV
        taux_renouvellement (%/an) = linéaire renouvelé (m) / 1000 / longueur_km × 100
    """
    if not isinstance(donnees, dict) or not donnees:
        raise ContratsError("donnees : objet requis")
    try:
        annee = int(annee)
    except (TypeError, ValueError) as e:
        raise ContratsError(f"annee : entier requis ({annee!r})") from e
    if not 1900 <= annee <= 2200:
        raise ContratsError(f"annee hors plage : {annee}")
    jours = 366 if calendar.isleap(annee) else 365

    vmd = _nombre(donnees.get("volume_mis_en_distribution_m3"),
                  "donnees.volume_mis_en_distribution_m3", mini=0.0)
    if vmd <= 0:
        raise ContratsError("donnees.volume_mis_en_distribution_m3 : > 0 requis")
    vca = _nombre(donnees.get("volume_consomme_autorise_m3"),
                  "donnees.volume_consomme_autorise_m3", mini=0.0)
    vexp = _nombre(donnees.get("volume_exporte_m3"), "donnees.volume_exporte_m3", mini=0.0, defaut=0.0)
    vserv = _nombre(donnees.get("volume_service_m3"), "donnees.volume_service_m3", mini=0.0, defaut=0.0)
    longueur_km = _nombre(donnees.get("longueur_reseau_km"), "donnees.longueur_reseau_km", mini=0.0)
    if longueur_km <= 0:
        raise ContratsError("donnees.longueur_reseau_km : > 0 requis")
    lin_ren_m = _nombre(donnees.get("lineaire_renouvele_m"), "donnees.lineaire_renouvele_m", mini=0.0)
    nb_fuites = donnees.get("nb_fuites_reparees")
    nb_fuites = int(_nombre(nb_fuites, "donnees.nb_fuites_reparees", mini=0.0, defaut=0.0)) if nb_fuites not in (None, "") else None

    pertes_m3 = vmd - vca - vexp - vserv
    if pertes_m3 < 0:
        raise ContratsError(
            f"volumes incohérents : pertes négatives ({round(pertes_m3, 3)} m³) — "
            "VMD < VCA + exporté + service")
    pertes_m3_j = pertes_m3 / jours
    ilp = pertes_m3 / (longueur_km * jours)
    ilv_pct = pertes_m3 / vmd * 100.0
    rendement_pct = 100.0 - ilv_pct
    taux_ren_pct = lin_ren_m / 1000.0 / longueur_km * 100.0
    duree_ren_ans = round(100.0 / taux_ren_pct, 2) if taux_ren_pct > 0 else None

    return {
        "annee": annee,
        "jours_annee": jours,
        "volumes": {
            "volume_mis_en_distribution_m3": vmd,
            "volume_consomme_autorise_m3": vca,
            "volume_exporte_m3": vexp,
            "volume_service_m3": vserv,
            "pertes_m3": round(pertes_m3, 6),
        },
        "indicateurs": {
            "pertes_m3_j": round(pertes_m3_j, 6),
            "ilp_m3_j_km": round(ilp, 6),
            "ilv_pct": round(ilv_pct, 4),
            "rendement_pct": round(rendement_pct, 4),
            "longueur_reseau_km": longueur_km,
            "lineaire_renouvele_m": lin_ren_m,
            "taux_renouvellement_pct": round(taux_ren_pct, 4),
            "duree_renouvellement_ans": duree_ren_ans,
            "nb_fuites_reparees": nb_fuites,
            "fuites_par_100km": (round(nb_fuites / longueur_km * 100.0, 4)
                                  if nb_fuites is not None else None),
        },
        "classes": {
            "ilp": _classe(ilp, CLASSES_ILP),
            "renouvellement": _classe(taux_ren_pct, CLASSES_RENOUVELLEMENT),
        },
        "unites": {
            "volume_*_m3": "m³", "pertes_m3": "m³", "pertes_m3_j": "m³/j",
            "ilp_m3_j_km": "m³/j/km", "ilv_pct": "%", "rendement_pct": "%",
            "longueur_reseau_km": "km", "lineaire_renouvele_m": "m",
            "taux_renouvellement_pct": "%/an", "duree_renouvellement_ans": "an",
            "fuites_par_100km": "fuites/100 km",
        },
        "sources": _SOURCE_RPQS,
    }


def rpqs_json(donnees_json: str, annee: int = 2024) -> Dict[str, Any]:
    """Variante JSON de ``rpqs`` (données annuelles en chaîne JSON)."""
    return rpqs(_parse_json_dict(donnees_json, "donnees_json"), annee=annee)
