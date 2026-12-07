"""
Réseaux d'assainissement avancés : SWMM/PySWMM (chantier C28, lot 9x).

Active le domaine futur `assainissement` (PySWMM) de `registry.DOMAINES_FUTURS`
en **import différé**, sur le pattern de `eaux_watertap.py` :

- partie **stdlib** (toujours disponible, déterministe) : lecture de fichiers INP
  SWMM (`lire_sections_inp` repris de `eaux_reseau`), inventaire du réseau de
  collecte (`inventaire_swmm`), méthode rationnelle (`debit_pointe_rational`),
  volume de ruissellement (`volume_ruissellement`) et injection d'une pluie de
  projet dans un INP (`injetter_pluie`) ;
- partie **moteur de simulation** (import différé) : `simuler_pyswmm` charge un
  réseau SWMM avec PySWMM, ajoute au besoin une pluie de projet, lance la
  simulation (ruissellement, écoulements) et extrait les volumes rejetés aux
  exutoires et les **débordements** aux nœuds. Sans PySWMM, une
  `AssainissementError` explicite est levée (skill indisponible avec message clair).

Toutes les sorties sont des dicts JSON-sérialisables avec unités et sources.

Compatibilité : Python 3.12+
"""

import os
import tempfile
from typing import Any, Dict, List, Optional

from hermes_local.espaces.eaux import EauxError
from hermes_local.espaces.eaux_reseau import (
    ACRE_EN_HA,
    FACTEURS_DEBIT_M3_S,
    FACTEURS_VOLUME_M3,
    UNITES_US,
    _ecrire_sections_inp,
    _fmt_hhmm,
    _r,
    lire_sections_inp,
)


class AssainissementError(EauxError):
    """Erreur du domaine assainissement (fichier INP illisible, PySWMM absent, paramètres invalides...)."""


SECTIONS_SWMM_EFFECTIFS = ("SUBCATCHMENTS", "JUNCTIONS", "STORAGE", "CONDUITS", "OUTFALLS",
                           "PUMPS", "ORIFICES", "WEIRS", "DIVIDERS", "RAINGAGES",
                           "TIMESERIES", "CONTROLS")


def infos_unites_swmm(chemin_fichier: str) -> Dict[str, Any]:
    """Unité de débit SWMM du fichier INP ([OPTIONS] FLOW_UNITS, défaut CFS) + facteurs SI."""
    sections = lire_sections_inp(chemin_fichier)
    unite = "CFS"
    for row in sections.get("OPTIONS", []):
        if row and row[0].upper() == "FLOW_UNITS" and len(row) > 1:
            unite = row[1].upper()
    if unite not in FACTEURS_DEBIT_M3_S:
        raise AssainissementError(f"FLOW_UNITS INP inconnue : {unite!r} "
                                  f"(attendu : {sorted(FACTEURS_DEBIT_M3_S)})")
    return {
        "unite_debit_inp": unite,
        "systeme": "US" if unite in UNITES_US else "SI",
        "facteur_debit_m3_s": FACTEURS_DEBIT_M3_S[unite],
        "facteur_volume_m3": FACTEURS_VOLUME_M3[unite],
        "surface_en_acres": unite in UNITES_US,
    }


# ---------------------------------------------------------------------------
# Inventaire SWMM (stdlib, déterministe)
# ---------------------------------------------------------------------------

def inventaire_swmm(chemin_fichier: str) -> Dict[str, Any]:
    """
    Inventaire d'un réseau d'assainissement depuis un fichier INP SWMM (stdlib).

    Effectifs par section, surface totale des sous-bassins (ha), imperméabilité
    moyenne pondérée (%), longueur des conduits, options et pluies déclarées.
    """
    sections = lire_sections_inp(chemin_fichier)
    if not ({"SUBCATCHMENTS", "CONDUITS", "OUTFALLS"} & set(sections)):
        raise AssainissementError(f"{chemin_fichier!r} ne ressemble pas à un INP SWMM "
                                  "(sections SUBCATCHMENTS/CONDUITS/OUTFALLS absentes)")
    infos = infos_unites_swmm(chemin_fichier)
    en_acres = infos["surface_en_acres"]

    effectifs = {s: len(sections.get(s, [])) for s in SECTIONS_SWMM_EFFECTIFS}

    surface_totale = 0.0
    surface_pond = 0.0
    imperv_pond = 0.0
    for row in sections.get("SUBCATCHMENTS", []):
        if len(row) < 6:
            continue
        try:
            aire = float(row[3])          # acres (US) ou hectares (SI)
            imperv = float(row[5])        # %
        except ValueError:
            continue
        surface_totale += aire
        surface_pond += aire
        imperv_pond += aire * imperv
    surface_totale_ha = surface_totale * ACRE_EN_HA if en_acres else surface_totale
    imperv_moyenne_pct = (imperv_pond / surface_pond) if surface_pond > 0 else None

    longueur_conduits_m = 0.0
    for row in sections.get("CONDUITS", []):
        if len(row) > 3:
            try:
                longueur_conduits_m += float(row[3])
            except ValueError:
                pass

    options: Dict[str, str] = {}
    for row in sections.get("OPTIONS", []):
        if len(row) > 1:
            options[row[0].upper()] = row[1]

    pluies = [{"raingage": r[0], "type": r[1] if len(r) > 1 else "",
               "timeseries": r[2] if len(r) > 2 else ""}
              for r in sections.get("RAINGAGES", [])]

    return {
        "fichier_inp": chemin_fichier,
        "type": "assainissement_SWMM",
        "unite_debit_inp": infos["unite_debit_inp"],
        "systeme_unites": infos["systeme"],
        "unites": {"surface_ha": "ha", "impermeabilite_pct": "%",
                   "longueur_conduits_m": "m"},
        "effectifs": effectifs,
        "surface_totale_ha": _r(surface_totale_ha, 3),
        "impermeabilite_moyenne_pct": _r(imperv_moyenne_pct, 2),
        "longueur_conduits_m": _r(longueur_conduits_m, 3),
        "options": options,
        "pluies_declarees": pluies,
        "sources": ["fichier INP SWMM (format US EPA SWMM 5.x)",
                    "conversion unités INP -> SI (tables FACTEURS_*, ACRE_EN_HA)"],
    }


# ---------------------------------------------------------------------------
# Hydraulique urbaine déterministe (stdlib, niveau 3)
# ---------------------------------------------------------------------------

def debit_pointe_rational(surface_ha: float, coefficient_ruissellement: float,
                          intensite_mm_h: float) -> Dict[str, Any]:
    """
    Débit de pointe par la méthode rationnelle : Q(L/s) = C · i(mm/h) · A(ha) / 0.36.

    Valide pour les petits bassins versants (< ~200 ha) avec pluie uniforme.
    Niveau 3 : corrélation empirique, non calée sur site.
    """
    if surface_ha <= 0:
        raise AssainissementError("surface_ha > 0 requis")
    if not 0.0 < coefficient_ruissellement <= 1.0:
        raise AssainissementError("coefficient_ruissellement dans ]0, 1] requis")
    if intensite_mm_h <= 0:
        raise AssainissementError("intensite_mm_h > 0 requis")
    q_l_s = coefficient_ruissellement * intensite_mm_h * surface_ha / 0.36
    return {
        "formule": "Q(L/s) = C · i(mm/h) · A(ha) / 0.36",
        "surface_ha": surface_ha,
        "coefficient_ruissellement": coefficient_ruissellement,
        "intensite_mm_h": intensite_mm_h,
        "debit_pointe_l_s": _r(q_l_s, 2),
        "debit_pointe_m3_h": _r(q_l_s * 3.6 / 1000.0, 3),
        "unites": {"debit_pointe_l_s": "L/s", "debit_pointe_m3_h": "m³/h"},
        "confiance_suggeree": 3,
        "warnings": ["méthode rationnelle : petits bassins (< ~200 ha), pluie uniforme, "
                     "non calée sur site — majorer selon la sensibilité du milieu récepteur"],
        "sources": ["méthode rationnelle classique (NF EN 752, guides d'assainissement)"],
    }


def volume_ruissellement(surface_ha: float, coefficient_ruissellement: float,
                         pluie_mm: float) -> Dict[str, Any]:
    """
    Volume de ruissellement d'une averse : V(m³) = C · P(mm) · A(ha) · 10.

    Niveau 3 : bilan simplifié (pas d'infiltration ni de stockage modélisés).
    """
    if surface_ha <= 0:
        raise AssainissementError("surface_ha > 0 requis")
    if not 0.0 < coefficient_ruissellement <= 1.0:
        raise AssainissementError("coefficient_ruissellement dans ]0, 1] requis")
    if pluie_mm <= 0:
        raise AssainissementError("pluie_mm > 0 requis")
    volume_m3 = coefficient_ruissellement * pluie_mm * surface_ha * 10.0
    return {
        "formule": "V(m³) = C · P(mm) · A(ha) · 10",
        "surface_ha": surface_ha,
        "coefficient_ruissellement": coefficient_ruissellement,
        "pluie_mm": pluie_mm,
        "volume_ruissellement_m3": _r(volume_m3, 3),
        "unites": {"volume_ruissellement_m3": "m³", "pluie_mm": "mm"},
        "confiance_suggeree": 3,
        "warnings": ["volume théorique de ruissellement (hors infiltration, stockage, "
                     "évaporation) — non calé sur site"],
        "sources": ["bilan volumique simplifié (1 mm sur 1 ha = 10 m³)"],
    }


# ---------------------------------------------------------------------------
# Injection d'une pluie de projet dans un INP SWMM (stdlib)
# ---------------------------------------------------------------------------

def injetter_pluie(chemin_fichier: str, pluie_mm_h: float, duree_h: float,
                   chemin_dest: Optional[str] = None) -> Dict[str, Any]:
    """
    Produit un INP dérivé avec une **averse rectangulaire de projet** :
    un pluviomètre `RG_HERMES` (intensité `pluie_mm_h` constante sur `duree_h`)
    rattaché à tous les sous-bassins. Si `chemin_dest` est None, fichier temporaire.
    """
    if not chemin_fichier or not os.path.isfile(chemin_fichier):
        raise AssainissementError(f"fichier INP introuvable : {chemin_fichier!r}")
    if pluie_mm_h <= 0:
        raise AssainissementError("pluie_mm_h > 0 requis")
    if duree_h <= 0:
        raise AssainissementError("duree_h > 0 requis")
    if chemin_dest is None:
        fd, chemin_dest = tempfile.mkstemp(prefix="hermes_pluie_", suffix=".inp")
        os.close(fd)

    sections = lire_sections_inp(chemin_fichier)
    sections["RAINGAGES"] = [["RG_HERMES", "INTENSITY", "TS_HERMES", "1:00", "1.0"]]
    ts = [r for r in sections.get("TIMESERIES", [])
          if not (len(r) >= 1 and r[0].upper() == "TS_HERMES")]
    ts += [["TS_HERMES", "0:00", repr(float(pluie_mm_h))],
           ["TS_HERMES", _fmt_hhmm(duree_h), repr(float(pluie_mm_h))],
           ["TS_HERMES", _fmt_hhmm(duree_h + 1.0 / 60.0), "0.0"]]
    sections["TIMESERIES"] = ts
    nb_sous_bassins = 0
    if "SUBCATCHMENTS" in sections:
        for row in sections["SUBCATCHMENTS"]:
            if len(row) >= 3:
                row[1] = "RG_HERMES"
                nb_sous_bassins += 1
    # réordonne : toute section ajoutée doit apparaître avant [END]
    corps = {k: v for k, v in sections.items() if k != "END"}
    _ecrire_sections_inp(corps, chemin_dest)
    return {
        "chemin_source": chemin_fichier,
        "chemin_dest": chemin_dest,
        "pluie_mm_h": pluie_mm_h,
        "duree_h": duree_h,
        "forme_averse": "rectangulaire (intensité constante)",
        "nb_sous_bassins": nb_sous_bassins,
        "unites": {"pluie_mm_h": "mm/h", "duree_h": "h"},
        "sources": ["fichier INP SWMM source", "hyétogramme de projet injecté (RG_HERMES/TS_HERMES)"],
    }


# ---------------------------------------------------------------------------
# PySWMM : simulation (import différé, pattern eaux_watertap.py)
# ---------------------------------------------------------------------------

def disponibilite_pyswmm() -> Dict[str, Any]:
    """Disponibilité de PySWMM sur la machine (sans lever d'erreur)."""
    try:
        import pyswmm  # noqa: F401  (import différé volontaire)
        return {"bibliotheque": "pyswmm", "disponible": True,
                "version": getattr(pyswmm, "__version__", "inconnue"),
                "commande_installation": None}
    except ImportError:
        return {"bibliotheque": "pyswmm", "disponible": False, "version": None,
                "commande_installation": "pip install pyswmm",
                "note": "dépendance optionnelle (extra 'reseaux'), voir docs/eaux-reseaux-avances.md"}


def simuler_pyswmm(chemin_fichier: str, pluie_mm_h: float = 0.0,
                   duree_h: float = 6.0) -> Dict[str, Any]:
    """
    Charge un réseau d'assainissement (INP SWMM) avec PySWMM et lance la simulation.

    Si `pluie_mm_h` > 0, une averse rectangulaire de projet est injectée dans un
    INP dérivé (voir `injetter_pluie`) avant la simulation. Extrait les volumes
    rejetés aux exutoires, le ruissellement total et les **débordements** aux nœuds
    (volumes inondés), ainsi que les débits max des conduits. Unités SI en sortie.

    Import différé : sans PySWMM, lève une AssainissementError explicite.
    Niveau 4 : modèle non calé sur site.
    """
    if not chemin_fichier or not os.path.isfile(chemin_fichier):
        raise AssainissementError(f"fichier INP introuvable : {chemin_fichier!r}")
    if pluie_mm_h < 0 or (pluie_mm_h > 0 and duree_h <= 0):
        raise AssainissementError("pluie_mm_h >= 0 et, si pluie > 0, duree_h > 0 requis")
    dispo = disponibilite_pyswmm()
    if not dispo["disponible"]:
        raise AssainissementError(
            "PySWMM non installé — skill eaux_pyswmm_modele indisponible : "
            "`pip install pyswmm` (voir docs/eaux-reseaux-avances.md)")

    import pyswmm  # import différé (pattern eaux_watertap.py)
    from pyswmm import Links, Nodes, Outfalls, Simulation

    infos = infos_unites_swmm(chemin_fichier)
    f_vol = infos["facteur_volume_m3"]
    f_debit = infos["facteur_debit_m3_s"]

    inp = chemin_fichier
    injection: Optional[Dict[str, Any]] = None
    if pluie_mm_h > 0:
        injection = injetter_pluie(chemin_fichier, pluie_mm_h, duree_h)
        inp = injection["chemin_dest"]

    with Simulation(inp) as sim:
        nodes = Nodes(sim)
        links = Links(sim)
        outfalls = Outfalls(sim)
        for _step in sim:
            pass  # avance jusqu'à la fin de la simulation définie dans l'INP

        debordements: List[Dict[str, Any]] = []
        for n in nodes:
            st = getattr(n, "statistics", None)
            st = st if isinstance(st, dict) else {}
            v = st.get("flooding_loss_volume")
            if v is None:
                v = getattr(n, "flooding_losses", 0.0) or 0.0
            v_m3 = float(v) * f_vol
            if v_m3 > 0:
                debordements.append({"noeud": n.nodeid, "volume_deborde_m3": _r(v_m3, 3)})
        debordements.sort(key=lambda d: d["volume_deborde_m3"] or 0.0, reverse=True)

        rejet_exutoires_m3 = 0.0
        for o in outfalls:
            st = getattr(o, "statistics", None)
            st = st if isinstance(st, dict) else {}
            v = st.get("total_inflow")
            if v is None:
                v = getattr(o, "total_inflow", 0.0) or 0.0
            rejet_exutoires_m3 += float(v) * f_vol

        conduits: List[Dict[str, Any]] = []
        for l in links:
            st = getattr(l, "statistics", None)
            st = st if isinstance(st, dict) else {}
            q = st.get("peak_flow")
            if q is None:
                q = getattr(l, "peak_flow", 0.0) or 0.0
            conduits.append({"conduit": l.linkid, "debit_max_m3_s": _r(float(q) * f_debit, 9)})
        conduits.sort(key=lambda c: c["debit_max_m3_s"] or 0.0, reverse=True)

        ruissellement_m3 = None
        try:
            from pyswmm import Subcatchments
            total = 0.0
            for sc in Subcatchments(sim):
                st = getattr(sc, "statistics", None)
                st = st if isinstance(st, dict) else {}
                v = st.get("total_runoff")
                if v is None:
                    v = getattr(sc, "total_runoff", 0.0) or 0.0
                total += float(v) * f_vol
            ruissellement_m3 = _r(total, 3)
        except ImportError:
            ruissellement_m3 = None

    return {
        "modele": f"PySWMM {dispo['version']}",
        "fichier_inp": chemin_fichier,
        "pluie_mm_h": pluie_mm_h if pluie_mm_h > 0 else None,
        "duree_pluie_h": duree_h if pluie_mm_h > 0 else None,
        "injection_pluie": injection,
        "unite_debit_inp": infos["unite_debit_inp"],
        "unites": {"volumes_m3": "m³", "debits_m3_s": "m³/s"},
        "volumes": {
            "rejet_exutoires_m3": _r(rejet_exutoires_m3, 3),
            "debordements_total_m3": _r(sum(d["volume_deborde_m3"] or 0.0
                                            for d in debordements), 3),
            "ruissellement_total_m3": ruissellement_m3,
        },
        "nb_noeuds_debordes": len(debordements),
        "noeuds_debordes": debordements[:10],
        "conduits_debit_max": conduits[:10],
        "confiance_suggeree": 4,
        "warnings": ["modèle non calé sur site (niveau 4) — caler sur des mesures de "
                     "débit/niveau avant usage réglementaire",
                     "si pluie_mm_h > 0 : averse rectangulaire de projet (pas de "
                     "hyétogramme de projet type Chicago/alternating block)"],
        "sources": [f"pyswmm {dispo['version']}", f"fichier INP SWMM {chemin_fichier}",
                    "conversion volumes INP -> m³ (table FACTEURS_VOLUME_M3)"],
    }
