"""
Reporting ESG / CSRD eau (chantier C41, lot 9d) — indicateurs ESRS E3.

Prélèvements par source, rejets par destination, consommation nette, intensité
eau (par produit et par chiffre d'affaires), trajectoire de réduction et export
d'un état de durabilité (CSRD / ESRS E3 « Ressources hydriques et marines »,
règlement délégué (UE) 2023/2772).

Pur Python (stdlib uniquement), 100 % local et déterministe : aucun appel LLM
dans les calculs (règle C19). Extension de `eaux_acv` (espaces/eaux_phase3.py)
**en import différé** : ce module ne modifie aucun fichier existant. L'export
XBRL/ESEF (arelle) reste un domaine futur — zéro dépendance lourde par défaut.

Niveaux de confiance : 1 (bilans de conservation exacts sur données déclarées)
à 2 (indicateurs transverses dépendant de la qualité des données déclarées).

Compatibilité : Python 3.12+
"""

import html
import json
import math
import unicodedata
from datetime import date
from typing import Any, Dict, List, Tuple


class EauxESGError(Exception):
    """Erreur de reporting ESG/CSRD eau (JSON invalide, paramètre hors bornes...)."""


# Sources de prélèvement ESRS E3-5 : eau de surface, souterraine, de mer,
# produite (procédé) et eau de réseau tiers (municipal / achat).
SOURCES_PRELEVEMENT: Tuple[str, ...] = (
    "eau_surface", "eau_souterraine", "eau_mer", "eau_produite", "reseau_tiers",
)
# Destinations de rejet ESRS E3-5 (pas d'« eau produite » côté rejet).
DESTINATIONS_REJET: Tuple[str, ...] = (
    "eau_surface", "eau_souterraine", "eau_mer", "reseau_tiers",
)

_LIBELLES_SOURCES: Dict[str, str] = {
    "eau_surface": "Eau de surface (rivières, lacs, retenues)",
    "eau_souterraine": "Eau souterraine (forages, nappe)",
    "eau_mer": "Eau de mer / saumâtre",
    "eau_produite": "Eau produite (procédé, condensats)",
    "reseau_tiers": "Eau de réseau public / tiers (municipal, achat)",
}
_LIBELLES_DESTINATIONS: Dict[str, str] = {
    "eau_surface": "Rejet vers eau de surface",
    "eau_souterraine": "Rejet vers eau souterraine (infiltration)",
    "eau_mer": "Rejet vers la mer",
    "reseau_tiers": "Rejet vers réseau d'assainissement tiers / STEP",
}

# Alias acceptés (français, accents, espaces) -> clé canonique.
_ALIAS_SOURCES: Dict[str, List[str]] = {
    "eau_surface": ["eau de surface", "surface", "rivières", "lacs", "retenues", "eau douce"],
    "eau_souterraine": ["eau souterraine", "souterraine", "nappe", "forage", "puits"],
    "eau_mer": ["eau de mer", "mer", "saumâtre", "eau de mer/saumâtre"],
    "eau_produite": ["eau produite", "produite", "condensats", "process"],
    "reseau_tiers": ["réseau tiers", "reseau tiers", "tiers", "municipal", "eau potable",
                     "achat d'eau", "réseau public", "reseau public", "step externe"],
}


def _compact(cle: str) -> str:
    """Normalise une clé : minuscules, sans accents ni séparateurs."""
    n = unicodedata.normalize("NFKD", str(cle).strip().lower())
    return "".join(c for c in n if c.isalnum())


def _alias_compact() -> Dict[str, str]:
    table: Dict[str, str] = {}
    for canon, alias in _ALIAS_SOURCES.items():
        table[_compact(canon)] = canon
        for a in alias:
            table[_compact(a)] = canon
    return table


_ALIAS_COMPACT = _alias_compact()


def _cle_canonique(cle: str, attendues: Tuple[str, ...], label: str) -> str:
    canon = _ALIAS_COMPACT.get(_compact(cle))
    if canon is None or canon not in attendues:
        raise EauxESGError(
            f"{label} : source/destination inconnue '{cle}' "
            f"(attendu : {', '.join(attendues)} ou alias français)")
    return canon


def _num(v: Any, label: str) -> float:
    """Coerce un paramètre numérique (accepte les chaînes venant du CLI/LLM)."""
    if isinstance(v, bool):
        raise EauxESGError(f"{label} doit être un nombre (reçu : {v!r})")
    try:
        f = float(v)
    except (TypeError, ValueError) as e:
        raise EauxESGError(f"{label} doit être un nombre (reçu : {v!r})") from e
    if math.isnan(f) or math.isinf(f):
        raise EauxESGError(f"{label} doit être fini (reçu : {v!r})")
    return f


def _parse_bilan(donnees_json: str, attendues: Tuple[str, ...], label: str) -> Dict[str, float]:
    """Parse un JSON {source: m3} en clés canoniques, volumes >= 0 vérifiés."""
    if not str(donnees_json).strip():
        return {}
    try:
        data = json.loads(donnees_json)
    except json.JSONDecodeError as e:
        raise EauxESGError(f"{label} : JSON invalide ({e})") from e
    if not isinstance(data, dict):
        raise EauxESGError(f"{label} : objet JSON attendu, ex. {{\"eau_surface\": 1200, \"reseau_tiers\": 300}}")
    out: Dict[str, float] = {}
    for cle, val in data.items():
        canon = _cle_canonique(cle, attendues, label)
        v = _num(val, f"{label}[{cle}]")
        if v < 0:
            raise EauxESGError(f"{label}[{cle}] : volume négatif ({v})")
        out[canon] = out.get(canon, 0.0) + v
    return out


def prelevements_bilan(prelevements_json: str, rejets_json: str = "",
                       recyclage_m3: float = 0.0,
                       part_zone_stress_pct: float = 0.0) -> Dict[str, Any]:
    """Bilan annuel des prélèvements par source (ESRS E3-5) et des rejets par destination.

    `prelevements_json` : {"eau_surface": m3, "eau_souterraine": m3, "eau_mer": m3,
    "eau_produite": m3, "reseau_tiers": m3} (alias français acceptés, m3/an).
    `rejets_json` : idem côté rejets {"eau_surface": ..., "reseau_tiers": ...}.
    Consommation nette ESRS E3-4 = prélèvements totaux − rejets totaux.

    Niveau 1 : bilan de conservation exact sur données déclarées.
    """
    prel = _parse_bilan(prelevements_json, SOURCES_PRELEVEMENT, "prelevements_json")
    if not prel:
        raise EauxESGError(
            "prelevements_json : au moins une source de prélèvement requise "
            f"({', '.join(SOURCES_PRELEVEMENT)})")
    rejets = _parse_bilan(rejets_json, DESTINATIONS_REJET, "rejets_json")
    rec = _num(recyclage_m3, "recyclage_m3")
    if rec < 0:
        raise EauxESGError(f"recyclage_m3 >= 0 requis (reçu : {recyclage_m3!r})")
    stress = _num(part_zone_stress_pct, "part_zone_stress_pct")
    if not 0.0 <= stress <= 100.0:
        raise EauxESGError(f"part_zone_stress_pct dans [0, 100] requis (reçu : {part_zone_stress_pct!r})")

    total_prel = sum(prel.values())
    total_rejets = sum(rejets.values())
    conso = total_prel - total_rejets
    warnings: List[str] = []
    if rejets and conso < 0:
        warnings.append("rejets totaux > prélèvements totaux : consommation nette négative "
                        "incohérente (vérifier compteurs et périmètre)")
    if total_prel > 0 and rec > total_prel:
        warnings.append("recyclage déclaré > prélèvements totaux (vérifier la mesure)")
    if not rejets:
        warnings.append("aucun rejet déclaré : consommation nette = prélèvements totaux (hypothèse)")

    par_source = {
        s: {"libelle": _LIBELLES_SOURCES[s], "m3": round(prel.get(s, 0.0), 6),
            "part_pourcent": round(prel.get(s, 0.0) / total_prel * 100.0, 4) if total_prel > 0 else 0.0}
        for s in SOURCES_PRELEVEMENT
    }
    par_dest = {
        d: {"libelle": _LIBELLES_DESTINATIONS[d], "m3": round(rejets.get(d, 0.0), 6),
            "part_pourcent": round(rejets.get(d, 0.0) / total_rejets * 100.0, 4) if total_rejets > 0 else 0.0}
        for d in DESTINATIONS_REJET
    }
    return {
        "modele": "bilan prélèvements/rejets ESRS E3-5 + consommation nette E3-4",
        "confiance": 1,
        "prelevements_total_m3": round(total_prel, 6),
        "prelevements_par_source": par_source,
        "rejets_total_m3": round(total_rejets, 6),
        "rejets_par_destination": par_dest,
        "consommation_nette_m3": round(conso, 6),  # ESRS E3-4
        "recyclage_m3": round(rec, 6),
        "part_recyclee_pourcent": round(rec / total_prel * 100.0, 4) if total_prel > 0 else None,
        "part_prelevements_zone_stress_pourcent": stress,
        "unites": {"volumes": "m3/an", "parts": "%"},
        "sources": ["données déclarées (compteurs site, factures eau de réseau) — ESRS E3-5"],
        "warnings": warnings,
    }


def intensite_eau(prelevements_m3: float = 0.0, consommation_m3: float = -1.0,
                  production_unites: float = 0.0, ca_net_eur: float = 0.0) -> Dict[str, Any]:
    """Intensité eau (ESRS E3-4) : m3 par unité produite et m3 par € de CA net.

    `consommation_m3` < 0 -> intensité calculée sur les prélèvements (noté en warning).
    Au moins un dénominateur requis : `production_unites` > 0 ou `ca_net_eur` > 0.

    Niveau 2 : le calcul est exact mais dépend de la qualité du dénominateur déclaré.
    """
    prel = _num(prelevements_m3, "prelevements_m3")
    if prel <= 0:
        raise EauxESGError(f"prelevements_m3 > 0 requis (reçu : {prelevements_m3!r})")
    conso = _num(consommation_m3, "consommation_m3")
    warnings: List[str] = []
    if conso < 0:
        conso = prel
        warnings.append("consommation_m3 non fournie : intensités calculées sur les prélèvements")
    prod = _num(production_unites, "production_unites")
    ca = _num(ca_net_eur, "ca_net_eur")
    if prod < 0 or ca < 0:
        raise EauxESGError("production_unites et ca_net_eur >= 0 requis")
    if prod <= 0 and ca <= 0:
        raise EauxESGError("au moins un dénominateur requis : production_unites > 0 ou ca_net_eur > 0")

    res: Dict[str, Any] = {
        "modele": "intensité eau ESRS E3-4",
        "confiance": 2,
        "prelevements_m3": prel,
        "consommation_m3": conso,
        "unites": {"intensite_produit": "m3/unité produite",
                   "intensite_ca": "m3/€ CA net (et m3/k€ CA net)"},
        "sources": ["volume déclaré (compteurs) ; dénominateur : production ou CA net déclaré"],
        "warnings": warnings,
    }
    if prod > 0:
        res["intensite_prelevement_m3_par_unite"] = round(prel / prod, 6)
        res["intensite_consommation_m3_par_unite"] = round(conso / prod, 6)
    if ca > 0:
        res["intensite_prelevement_m3_par_eur_ca"] = round(prel / ca, 9)
        res["intensite_prelevement_m3_par_kiloeur_ca"] = round(prel / ca * 1000.0, 6)
        res["intensite_consommation_m3_par_eur_ca"] = round(conso / ca, 9)
        res["intensite_consommation_m3_par_kiloeur_ca"] = round(conso / ca * 1000.0, 6)
    return res


def trajectoire(histo_json: str, objectif_reduction_pct: float = 30.0,
                annee_cible: int = 2030) -> Dict[str, Any]:
    """Trajectoire linéaire de réduction des prélèvements (cible ESRS E3-3).

    `histo_json` : {"2022": m3, "2023": m3, ...} — année de référence = max.
    La trajectoire va linéairement de la référence à `annee_cible` avec
    `objectif_reduction_pct` de baisse. TCAM (taux de croissance annuel moyen)
    négatif fourni à titre indicatif.

    Niveau 2 : projection déterministe sur données déclarées, non calée sur site.
    """
    if not str(histo_json).strip():
        raise EauxESGError("histo_json requis, ex. {\"2022\": 1200, \"2023\": 1100}")
    try:
        data = json.loads(histo_json)
    except json.JSONDecodeError as e:
        raise EauxESGError(f"histo_json : JSON invalide ({e})") from e
    if not isinstance(data, dict) or not data:
        raise EauxESGError("histo_json : objet non vide attendu {\"2022\": m3, ...}")
    histo: Dict[int, float] = {}
    for cle, val in data.items():
        try:
            annee = int(str(cle).strip())
        except ValueError as e:
            raise EauxESGError(f"histo_json : clé d'année invalide '{cle}'") from e
        v = _num(val, f"histo_json[{cle}]")
        if v < 0:
            raise EauxESGError(f"histo_json[{cle}] : volume négatif ({v})")
        histo[annee] = v
    obj = _num(objectif_reduction_pct, "objectif_reduction_pct")
    if not 0.0 <= obj <= 100.0:
        raise EauxESGError(f"objectif_reduction_pct dans [0, 100] requis (reçu : {objectif_reduction_pct!r})")
    cible_annee = int(_num(annee_cible, "annee_cible"))
    annee_ref = max(histo)
    if cible_annee <= annee_ref:
        raise EauxESGError(f"annee_cible ({cible_annee}) > annee de référence ({annee_ref}) requis")
    ref = histo[annee_ref]
    if ref <= 0:
        raise EauxESGError(f"prélèvement de l'année de référence {annee_ref} doit être > 0 (reçu : {ref})")
    val_cible = ref * (1.0 - obj / 100.0)
    n = cible_annee - annee_ref
    pente = (val_cible - ref) / n
    points = [{"annee": a, "prelevements_m3": round(ref + pente * (a - annee_ref), 3)}
              for a in range(annee_ref, cible_annee + 1)]
    tcam = ((val_cible / ref) ** (1.0 / n) - 1.0) * 100.0
    return {
        "modele": "trajectoire linéaire de réduction des prélèvements (ESRS E3-3)",
        "confiance": 2,
        "annee_reference": annee_ref,
        "prelevements_ref_m3": round(ref, 6),
        "historique_m3": {str(a): round(histo[a], 6) for a in sorted(histo)},
        "objectif_reduction_pourcent": obj,
        "annee_cible": cible_annee,
        "prelevements_cible_m3": round(val_cible, 3),
        "baisse_annuelle_m3": round(pente, 3),
        "tcam_pourcent": round(tcam, 3),
        "points_annuels": points,
        "unites": {"volumes": "m3/an", "taux": "%"},
        "sources": ["historique déclaré (compteurs site) ; objectif : cible volontaire déclarée"],
        "warnings": ["projection linéaire simplifiée, non calée sur site"],
    }


def _dp(id_esrs: str, libelle: str, valeur: Any, unite: str) -> Dict[str, Any]:
    return {"id_esrs": id_esrs, "libelle": libelle, "valeur": valeur, "unite": unite,
            "source": "données déclarées site (compteurs/factures) — calculs déterministes hermes-local"}


def indicateurs_esg(prelevements_json: str, rejets_json: str = "", recyclage_m3: float = 0.0,
                    part_zone_stress_pct: float = 0.0, production_unites: float = 0.0,
                    ca_net_eur: float = 0.0, perimetre: str = "", annee_fiscale: str = "",
                    histo_json: str = "", objectif_reduction_pct: float = -1.0,
                    annee_cible: int = 2030) -> Dict[str, Any]:
    """Indicateurs consolidés ESRS E3 (E3-4 consommation/intensité, E3-5 prélèvements/rejets).

    Assemble `prelevements_bilan` + `intensite_eau` (+ `trajectoire` si `histo_json`
    fourni) et produit la liste des datapoints ESRS E3 prêts pour l'export
    (`export_etat_durabilite`). Niveau 2 : agrégation transverse de données déclarées.
    """
    bilan = prelevements_bilan(prelevements_json, rejets_json=rejets_json,
                               recyclage_m3=recyclage_m3,
                               part_zone_stress_pct=part_zone_stress_pct)
    warnings: List[str] = list(bilan["warnings"])
    prod = _num(production_unites, "production_unites")
    ca = _num(ca_net_eur, "ca_net_eur")
    intensites: Dict[str, Any] | None = None
    if prod > 0 or ca > 0:
        intensites = intensite_eau(prelevements_m3=bilan["prelevements_total_m3"],
                                   consommation_m3=bilan["consommation_nette_m3"],
                                   production_unites=prod, ca_net_eur=ca)
        warnings.extend(intensites.get("warnings", []))
    else:
        warnings.append("aucun dénominateur (production_unites / ca_net_eur) : intensités non calculées")

    traj: Dict[str, Any] | None = None
    if str(histo_json).strip():
        if _num(objectif_reduction_pct, "objectif_reduction_pct") < 0:
            warnings.append("histo_json fourni sans objectif_reduction_pct >= 0 : trajectoire ignorée")
        else:
            traj = trajectoire(histo_json, objectif_reduction_pct=objectif_reduction_pct,
                               annee_cible=annee_cible)

    dp: List[Dict[str, Any]] = []
    # ESRS E3-5 — prélèvements et rejets
    dp.append(_dp("E3-5", "Prélèvements totaux d'eau", bilan["prelevements_total_m3"], "m3/an"))
    for s, d in bilan["prelevements_par_source"].items():
        if d["m3"] > 0:
            dp.append(_dp("E3-5", f"Prélèvements — {d['libelle']}", d["m3"], "m3/an"))
    dp.append(_dp("E3-5", "Part des prélèvements en zone de stress hydrique (déclarée)",
                  bilan["part_prelevements_zone_stress_pourcent"], "%"))
    if bilan["rejets_total_m3"] > 0:
        dp.append(_dp("E3-5", "Rejets totaux d'eau", bilan["rejets_total_m3"], "m3/an"))
        for d, rd in bilan["rejets_par_destination"].items():
            if rd["m3"] > 0:
                dp.append(_dp("E3-5", rd["libelle"], rd["m3"], "m3/an"))
    # ESRS E3-4 — consommation, recyclage, intensités
    dp.append(_dp("E3-4", "Consommation nette d'eau (prélèvements − rejets)",
                  bilan["consommation_nette_m3"], "m3/an"))
    if bilan["part_recyclee_pourcent"] is not None:
        dp.append(_dp("E3-4", "Part d'eau recyclée / réutilisée",
                      bilan["part_recyclee_pourcent"], "%"))
    if intensites:
        if intensites.get("intensite_prelevement_m3_par_unite") is not None:
            dp.append(_dp("E3-4", "Intensité eau (prélèvements) par unité produite",
                          intensites["intensite_prelevement_m3_par_unite"], "m3/unité"))
        if intensites.get("intensite_prelevement_m3_par_eur_ca") is not None:
            dp.append(_dp("E3-4", "Intensité eau (prélèvements) par CA net",
                          intensites["intensite_prelevement_m3_par_eur_ca"], "m3/€"))
    # ESRS E3-3 — trajectoire
    if traj:
        dp.append(_dp("E3-3", f"Objectif de réduction des prélèvements à {traj['annee_cible']} "
                              f"(vs {traj['annee_reference']})", -traj["objectif_reduction_pourcent"], "%"))
        dp.append(_dp("E3-3", f"Prélèvements cibles {traj['annee_cible']}",
                      traj["prelevements_cible_m3"], "m3/an"))

    esrs: Dict[str, List[Dict[str, Any]]] = {}
    for d in dp:
        esrs.setdefault(d["id_esrs"], []).append(d)

    return {
        "modele": "indicateurs consolidés ESRS E3 (CSRD) — eau",
        "confiance": 2,
        "bilan": bilan,
        "intensites": intensites,
        "trajectoire": traj,
        "esrs": esrs,
        "datapoints_esrs": dp,
        "metadonnees": {
            "norme": "CSRD — règlement délégué (UE) 2023/2772, ESRS E3 « Ressources hydriques et marines »",
            "perimetre": perimetre or "non précisé",
            "annee_fiscale": annee_fiscale or "non précisée",
            "genere_le": date.today().isoformat(),
            "outil": "hermes-local — eaux_esg (stdlib, déterministe, 100 % local)",
        },
        "unites": {"volumes": "m3/an", "parts": "%", "intensites": "m3/unité, m3/€ CA net"},
        "sources": ["données déclarées (compteurs site, factures, production, CA) — ESRS E3"],
        "warnings": warnings,
    }


def export_etat_durabilite(indicateurs_json: str, format_sortie: str = "json") -> Dict[str, Any]:
    """Export d'un état de durabilité eau (CSRD / ESRS E3) depuis des indicateurs.

    `indicateurs_json` : résultat de `indicateurs_esg` (clés `datapoints_esrs` +
    `metadonnees`, ou `esrs` groupé). `format_sortie` : json | markdown | html.
    L'export XBRL/ESEF reste un domaine futur (pas de dépendance lourde).

    Retourne un dict JSON-sérialisable : le rendu texte est dans la clé `export`.
    """
    if not str(indicateurs_json).strip():
        raise EauxESGError("indicateurs_json requis (résultat de indicateurs_esg)")
    try:
        ind = json.loads(indicateurs_json)
    except json.JSONDecodeError as e:
        raise EauxESGError(f"indicateurs_json : JSON invalide ({e})") from e
    if not isinstance(ind, dict):
        raise EauxESGError("indicateurs_json : objet JSON attendu")
    dp = ind.get("datapoints_esrs")
    if not isinstance(dp, list) or not dp:
        esrs = ind.get("esrs")
        if isinstance(esrs, dict):
            dp = [d for v in esrs.values() if isinstance(v, list) for d in v]
    if not isinstance(dp, list) or not dp:
        raise EauxESGError("aucun datapoint ESRS trouvé (clés attendues : datapoints_esrs ou esrs)")
    meta = ind.get("metadonnees") if isinstance(ind.get("metadonnees"), dict) else {}
    fmt = str(format_sortie or "json").strip().lower()
    if fmt not in ("json", "markdown", "html"):
        raise EauxESGError(f"format_sortie inconnu : '{format_sortie}' (attendu : json|markdown|html)")

    etat = {"etat_de_durabilite": {**meta, "datapoints": dp}}
    if fmt == "json":
        export = json.dumps(etat, ensure_ascii=False, indent=2)
    elif fmt == "markdown":
        lignes = [
            "# État de durabilité — eau (CSRD / ESRS E3)",
            "",
            f"- Périmètre : {meta.get('perimetre', 'non précisé')}",
            f"- Année fiscale : {meta.get('annee_fiscale', 'non précisée')}",
            f"- Généré le : {meta.get('genere_le', '')} — {meta.get('outil', 'hermes-local eaux_esg')}",
            f"- Norme : {meta.get('norme', 'CSRD — ESRS E3')}",
            "",
            "| Datapoint ESRS | Libellé | Valeur | Unité |",
            "|---|---|---|---|",
        ]
        lignes += [f"| {d['id_esrs']} | {d['libelle']} | {d['valeur']} | {d['unite']} |" for d in dp]
        export = "\n".join(lignes) + "\n"
    else:  # html
        rows = "".join(
            "<tr><td>{}</td><td>{}</td><td>{}</td><td>{}</td></tr>".format(
                html.escape(str(d["id_esrs"])), html.escape(str(d["libelle"])),
                html.escape(str(d["valeur"])), html.escape(str(d["unite"])))
            for d in dp)
        export = (
            "<html><head><meta charset='utf-8'><title>État de durabilité — eau (CSRD / ESRS E3)</title></head>"
            "<body><h1>État de durabilité — eau (CSRD / ESRS E3)</h1>"
            f"<p>Périmètre : {html.escape(str(meta.get('perimetre', 'non précisé')))} — "
            f"année fiscale : {html.escape(str(meta.get('annee_fiscale', 'non précisée')))} — "
            f"généré le {html.escape(str(meta.get('genere_le', '')))}</p>"
            "<table border='1' cellspacing='0' cellpadding='4'>"
            "<tr><th>Datapoint ESRS</th><th>Libellé</th><th>Valeur</th><th>Unité</th></tr>"
            f"{rows}</table></body></html>")
    return {
        "format": fmt,
        "nb_datapoints": len(dp),
        "export": export,
        "datapoints": dp,
        "unites": "voir le champ 'unite' de chaque datapoint",
        "sources": ["indicateurs_esg (hermes-local eaux_esg) — données déclarées site, calculs déterministes"],
    }


def acv_esg(fiche_json: str, prelevements_m3: float = 0.0) -> Dict[str, Any]:
    """Extension ESG/CSRD de `eaux_acv` (import différé de espaces/eaux_phase3.acv).

    Reprend le screening CO2 d'une fiche `eaux_filiere` (facteurs internes) et
    l'enrichit pour le reporting de durabilité : empreinte carbone totale, et
    si `prelevements_m3` > 0, intensité carbone (kg CO2e/m3 prélevé).
    Datapoint ESRS E1 (changement climatique) — hors périmètre E3 eau.
    """
    try:
        from hermes_local.espaces.eaux_phase3 import acv as _acv_filiere
    except ImportError as e:
        raise EauxESGError("module eaux_phase3 indisponible : extension ACV impossible") from e
    try:
        res = _acv_filiere(fiche_json)
    except Exception as e:
        raise EauxESGError(f"fiche ACV illisible (eaux_acv a levé : {e})") from e
    prel = _num(prelevements_m3, "prelevements_m3")
    if prel < 0:
        raise EauxESGError(f"prelevements_m3 >= 0 requis (reçu : {prelevements_m3!r})")
    total = res.get("total_kg_co2e")
    out: Dict[str, Any] = {
        "modele": "eaux_acv + extension ESG (CSRD) — empreinte carbone de la filière",
        "confiance": res.get("confiance"),
        "acv": res,
        "empreinte_carbone_kg_co2e": total,
        "datapoint_esrs": "ESRS E1 (changement climatique) — hors périmètre E3 eau",
        "unites": {"empreinte": "kg CO2e", "intensite": "kg CO2e/m3 prélevé"},
        "sources": ["facteurs d'émission internes (eaux_phase3, facteurs simplifiés) — screening, "
                    "Brightway2 reste un domaine futur pour l'ACV complète"],
        "warnings": ["facteurs internes simplifiés, non calés sur site"],
    }
    if prel > 0 and isinstance(total, (int, float)):
        out["intensite_carbone_kg_co2e_par_m3"] = round(total / prel, 6)
    return out
