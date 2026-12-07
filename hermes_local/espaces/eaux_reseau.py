"""
Réseaux d'eau potable avancés : EPANET/WNTR (chantier C28, lot 9x).

Active le domaine futur `reseau_avance` (WNTR/EPANET) de `registry.DOMAINES_FUTURS`
en **import différé**, sur le pattern de `eaux_watertap.py` :

- partie **stdlib** (toujours disponible, déterministe) : lecture de fichiers INP
  EPANET (`lire_sections_inp`), inventaire du réseau (`inventaire_epanet`) et
  schéma directeur synthétique (`schema_directeur`) ;
- partie **moteur de simulation** (import différé) : `simuler_hydraulique` charge un
  fichier INP avec WNTR (qui embarque le moteur EPANET), lance la simulation
  hydraulique et extrait pressions / débits aux nœuds et tronçons. Sans WNTR,
  une `ReseauError` explicite est levée (skill indisponible avec message clair).

Toutes les sorties sont des dicts JSON-sérialisables avec unités et sources.

Compatibilité : Python 3.12+
"""

import math
import os
import re
from typing import Any, Dict, List, Optional

from hermes_local.espaces.eaux import EauxError


class ReseauError(EauxError):
    """Erreur du domaine réseau (fichier INP illisible, WNTR absent, paramètres invalides...)."""


# ---------------------------------------------------------------------------
# Tables de conversion d'unités EPANET/SWMM (format INP, US EPA)
# ---------------------------------------------------------------------------

# Facteur de conversion du débit INP -> m3/s (1 unité de débit INP = facteur m3/s)
FACTEURS_DEBIT_M3_S: Dict[str, float] = {
    # système US
    "CFS": 0.0283168466,    # pieds cubes/s
    "GPM": 6.30901964e-5,   # gallons US/min
    "MGD": 0.0438126354,    # millions de gallons US/j
    "IMGD": 0.0526168,      # millions de gallons impériaux/j
    "AFD": 0.0142764,       # acre-pieds/j
    # système métrique
    "LPS": 1.0e-3,          # litres/s
    "LPM": 1.6666667e-5,    # litres/min
    "MLD": 0.0115741,       # millions de litres/j
    "CMH": 1.0 / 3600.0,    # m3/h
    "CMD": 1.0 / 86400.0,   # m3/j
}

# Unités de débit US (tête en pieds, diamètre de conduite en pouces, surface en acres)
UNITES_US = {"CFS", "GPM", "MGD", "IMGD", "AFD"}

# Facteur de conversion des volumes SWMM -> m3 (1 unité de volume SWMM = facteur m3)
FACTEURS_VOLUME_M3: Dict[str, float] = {
    "CFS": 0.0283168466,    # pieds cubes
    "GPM": 0.00378541184,   # gallons US
    "MGD": 3785.41184,      # millions de gallons US
    "IMGD": 4546.09,        # millions de gallons impériaux
    "AFD": 1233.48,         # acre-pieds
    "LPS": 0.001,           # litres
    "LPM": 0.001,           # litres
    "MLD": 1000.0,          # millions de litres
    "CMH": 1.0,             # m3
    "CMD": 1.0,             # m3
}

ACRE_EN_HA = 0.40468564224
POUCE_EN_MM = 25.4
PIED_EN_M = 0.3048


def _r(x: Any, n: int = 6) -> Optional[float]:
    """Arrondi JSON-sûr : None si NaN/inf/non numérique."""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    if math.isnan(v) or math.isinf(v):
        return None
    return round(v, n)


# ---------------------------------------------------------------------------
# Lecture générique de fichiers INP (EPANET et SWMM partagent le format [SECTION])
# ---------------------------------------------------------------------------

def lire_sections_inp(chemin_fichier: str) -> Dict[str, List[List[str]]]:
    """
    Parse un fichier INP (EPANET ou SWMM) en sections ordonnées.

    Retourne {"NOM_SECTION": [[mot1, mot2, ...], ...]} (clés en capitales).
    Les commentaires (`;` en début de ligne ou en fin de ligne) et les lignes
    vides sont ignorés ; les chaînes entre guillemets sont déquotées.
    """
    if not chemin_fichier or not os.path.isfile(chemin_fichier):
        raise ReseauError(f"fichier INP introuvable : {chemin_fichier!r}")
    sections: Dict[str, List[List[str]]] = {}
    courant: Optional[str] = None
    try:
        with open(chemin_fichier, encoding="utf-8", errors="replace") as f:
            for ligne in f:
                l = ligne.split(";", 1)[0].strip()
                if not l:
                    continue
                m = re.match(r"^\[([^\]]+)\]\s*$", l)
                if m:
                    courant = m.group(1).strip().upper()
                    sections.setdefault(courant, [])
                    continue
                if courant is None:
                    continue  # lignes avant la première section : ignorées
                toks = [t.strip("\"'") for t in re.findall(r'"[^"]*"|\'[^\']*\'|\S+', l)]
                if toks:
                    sections[courant].append(toks)
    except OSError as e:
        raise ReseauError(f"lecture impossible de {chemin_fichier!r} : {e}") from e
    if not sections:
        raise ReseauError(f"fichier INP vide ou sans section [..] : {chemin_fichier!r}")
    return sections


def _ecrire_sections_inp(sections: Dict[str, List[List[str]]], chemin_dest: str) -> None:
    """Réécrit un dict de sections en fichier INP (guillemets si espace dans un mot)."""
    corps = {k: v for k, v in sections.items() if k != "END"}
    with open(chemin_dest, "w", encoding="utf-8", newline="\n") as f:
        for nom, rows in corps.items():
            f.write(f"[{nom}]\n")
            for row in rows:
                f.write("  ".join(f'"{t}"' if " " in t else t for t in row) + "\n")
        f.write("[END]\n")


def _parse_hhmm(valeur: str) -> float:
    """Convertit 'HH:MM' (ou 'HH:MM:SS', ou heures décimales) en heures."""
    try:
        parties = valeur.strip().split(":")
        if len(parties) == 2:
            return int(parties[0]) + int(parties[1]) / 60.0
        if len(parties) == 3:
            return int(parties[0]) + int(parties[1]) / 60.0 + int(parties[2]) / 3600.0
        return float(valeur)
    except ValueError as e:
        raise ReseauError(f"durée illisible : {valeur!r} (attendu HH:MM)") from e


def _fmt_hhmm(h: float) -> str:
    """Formatte des heures décimales en 'H:MM' (format INP)."""
    hh = int(h)
    mm = int(round((h - hh) * 60.0))
    if mm == 60:
        hh += 1
        mm = 0
    return f"{hh}:{mm:02d}"


def infos_unites_inp(chemin_fichier: str) -> Dict[str, Any]:
    """Unité de débit du fichier INP ([OPTIONS] UNITS) et facteurs de conversion SI."""
    sections = lire_sections_inp(chemin_fichier)
    unite = "LPS"
    for row in sections.get("OPTIONS", []):
        if row and row[0].upper() == "UNITS" and len(row) > 1:
            unite = row[1].upper()
    if unite not in FACTEURS_DEBIT_M3_S:
        raise ReseauError(f"unité de débit INP inconnue : {unite!r} "
                          f"(attendu : {sorted(FACTEURS_DEBIT_M3_S)})")
    return {
        "unite_debit_inp": unite,
        "systeme": "US" if unite in UNITES_US else "SI",
        "facteur_debit_m3_s": FACTEURS_DEBIT_M3_S[unite],
        "tete_en_pieds": unite in UNITES_US,
    }


# ---------------------------------------------------------------------------
# Inventaire EPANET (stdlib, déterministe)
# ---------------------------------------------------------------------------

SECTIONS_EPANET_EFFECTIFS = ("JUNCTIONS", "RESERVOIRS", "TANKS", "PIPES", "PUMPS",
                             "VALVES", "DEMANDS", "PATTERNS", "EMITTERS", "CONTROLS")


def inventaire_epanet(chemin_fichier: str) -> Dict[str, Any]:
    """
    Inventaire d'un réseau AEP depuis un fichier INP EPANET (stdlib uniquement).

    Effectifs par section, longueur totale et diamètres des conduites, demande de
    base totale, options et temps de simulation. Unités normalisées SI en sortie.
    """
    sections = lire_sections_inp(chemin_fichier)
    if not ({"JUNCTIONS", "PIPES", "RESERVOIRS", "TANKS"} & set(sections)):
        raise ReseauError(f"{chemin_fichier!r} ne ressemble pas à un INP EPANET "
                          "(sections JUNCTIONS/PIPES/RESERVOIRS/TANKS absentes)")
    infos = infos_unites_inp(chemin_fichier)
    us = infos["tete_en_pieds"]
    f_debit = infos["facteur_debit_m3_s"]

    effectifs = {s: len(sections.get(s, [])) for s in SECTIONS_EPANET_EFFECTIFS}
    longueurs_m: List[float] = []
    diametres_mm: List[float] = []
    for row in sections.get("PIPES", []):
        if len(row) > 3:
            try:
                longueurs_m.append(float(row[3]))
            except ValueError:
                pass
        if len(row) > 4:
            try:
                d = float(row[4])
                diametres_mm.append(d * POUCE_EN_MM if us else d)
            except ValueError:
                pass
    demande_base = 0.0
    for row in sections.get("JUNCTIONS", []):
        if len(row) > 2:
            try:
                demande_base += float(row[2])
            except ValueError:
                pass
    for row in sections.get("DEMANDS", []):
        if len(row) > 1:
            try:
                demande_base += float(row[1])
            except ValueError:
                pass
    demande_base_m3_j = demande_base * f_debit * 86400.0

    options: Dict[str, str] = {}
    for row in sections.get("OPTIONS", []):
        if len(row) > 1:
            options[row[0].upper()] = row[1]
    temps: Dict[str, Any] = {}
    for row in sections.get("TIMES", []):
        if not row:
            continue
        cle = row[0].upper()
        if cle == "DURATION" and len(row) > 1:
            temps["duration_h"] = _parse_hhmm(row[1])
        elif cle == "HYDRAULIC TIMESTEP" and len(row) > 1:
            temps["hydraulic_timestep_h"] = _parse_hhmm(row[1])
        elif cle == "PATTERN TIMESTEP" and len(row) > 1:
            temps["pattern_timestep_h"] = _parse_hhmm(row[1])

    diametre_mode_mm = None
    if diametres_mm:
        freq: Dict[float, int] = {}
        for d in diametres_mm:
            freq[d] = freq.get(d, 0) + 1
        diametre_mode_mm = max(freq, key=lambda d: freq[d])

    return {
        "fichier_inp": chemin_fichier,
        "type": "AEP_EPANET",
        "unite_debit_inp": infos["unite_debit_inp"],
        "systeme_unites": infos["systeme"],
        "unites": {"longueur_m": "m", "diametre_mm": "mm", "demande_m3_j": "m³/j",
                   "duration_h": "h"},
        "effectifs": effectifs,
        "nb_troncons": len(sections.get("PIPES", [])),
        "longueur_totale_m": _r(sum(longueurs_m), 3) if longueurs_m else 0.0,
        "diametre_min_mm": _r(min(diametres_mm), 2) if diametres_mm else None,
        "diametre_max_mm": _r(max(diametres_mm), 2) if diametres_mm else None,
        "diametre_dominant_mm": _r(diametre_mode_mm, 2),
        "demande_base_totale_m3_j": _r(demande_base_m3_j, 3),
        "options": options,
        "temps": temps,
        "sources": ["fichier INP EPANET (format US EPA EPANET 2.x)",
                    "conversion unités INP -> SI (table FACTEURS_DEBIT_M3_S)"],
    }


# ---------------------------------------------------------------------------
# Schéma directeur (stdlib, synthèse préliminaire, confiance 3)
# ---------------------------------------------------------------------------

def schema_directeur(chemin_fichier: str) -> Dict[str, Any]:
    """
    Schéma directeur synthétique d'un réseau depuis son fichier INP (AEP ou SWMM).

    Détecte le type de réseau, produit l'inventaire et les indicateurs clés, et
    liste les actions recommandées (simulation hydraulique, sectorisation, pluie
    de projet...). Niveau 3 : synthèse préliminaire déterministe, non calée sur site.
    """
    sections = lire_sections_inp(chemin_fichier)
    type_reseau = ("assainissement_SWMM"
                   if {"SUBCATCHMENTS", "OUTFALLS", "CONDUITS"} & set(sections)
                   else "AEP_EPANET")
    if type_reseau == "AEP_EPANET":
        inv = inventaire_epanet(chemin_fichier)
        eff = inv["effectifs"]
        indicateurs = {
            "longueur_totale_m": inv["longueur_totale_m"],
            "diametre_dominant_mm": inv["diametre_dominant_mm"],
            "nb_noeuds": eff["JUNCTIONS"] + eff["RESERVOIRS"] + eff["TANKS"],
            "nb_sources": eff["RESERVOIRS"] + eff["TANKS"],
            "nb_pompes": eff["PUMPS"],
            "nb_vannes": eff["VALVES"],
            "demande_base_totale_m3_j": inv["demande_base_totale_m3_j"],
            "duration_simulation_h": inv["temps"].get("duration_h"),
        }
        actions = [
            "Lancer eaux_epanet_modele (WNTR/EPANET) pour obtenir pressions et débits en chaque nœud/tronçon",
            "Vérifier la pression minimale en heure de pointe au point haut (objectif usuel ≥ 15 mCE au branchement — à caler sur le règlement de service)",
            "Vérifier les vitesses en conduite (usuel 0,6–2,5 m/s) et les temps de séjour dans les bâches",
            "Sectoriser le réseau en DMA pour le bilan rendement/fuites (chantier C29)",
        ]
    else:
        from hermes_local.espaces.eaux_assainissement import inventaire_swmm  # import local anti-circulaire
        inv = inventaire_swmm(chemin_fichier)
        eff = inv["effectifs"]
        indicateurs = {
            "surface_totale_ha": inv["surface_totale_ha"],
            "impermeabilite_moyenne_pct": inv["impermeabilite_moyenne_pct"],
            "nb_sous_bassins": eff["SUBCATCHMENTS"],
            "nb_noeuds": eff["JUNCTIONS"] + eff["STORAGE"],
            "nb_conduits": eff["CONDUITS"],
            "nb_exutoires": eff["OUTFALLS"],
            "longueur_conduits_m": inv["longueur_conduits_m"],
        }
        actions = [
            "Définir la pluie de projet (période de retour selon NF EN 752 / PLU locaux) et lancer eaux_pyswmm_modele",
            "Quantifier les débordements (volumes aux nœuds inondés) et les rejets aux exutoires",
            "Vérifier le taux de remplissage des conduits et la capacité des exutoires",
            "Prévoir stockage / laminage si les débordements sont significatifs",
        ]
    return {
        "fichier_inp": chemin_fichier,
        "type_reseau": type_reseau,
        "inventaire": inv,
        "indicateurs": indicateurs,
        "actions_recommandees": actions,
        "confiance_suggeree": 3,
        "unites": inv["unites"],
        "warnings": ["schéma directeur préliminaire (niveau 3), non calé sur site — "
                     "valider par la simulation et les mesures de terrain"],
        "sources": ["fichier INP (EPANET ou SWMM)", "docs/eaux-reseaux-avances.md"],
    }


# ---------------------------------------------------------------------------
# WNTR / EPANET : simulation hydraulique (import différé, pattern eaux_watertap)
# ---------------------------------------------------------------------------

def disponibilite_wntr() -> Dict[str, Any]:
    """Disponibilité de WNTR sur la machine (sans lever d'erreur)."""
    try:
        import wntr  # noqa: F401  (import différé volontaire)
        return {"bibliotheque": "wntr", "disponible": True,
                "version": getattr(wntr, "__version__", "inconnue"),
                "commande_installation": None}
    except ImportError:
        return {"bibliotheque": "wntr", "disponible": False, "version": None,
                "commande_installation": "pip install wntr",
                "note": "dépendance optionnelle (extra 'reseaux'), voir docs/eaux-reseaux-avances.md"}


def simuler_hydraulique(chemin_fichier: str, duree_h: float = 24.0, pas_h: float = 1.0,
                        moteur: str = "epanet") -> Dict[str, Any]:
    """
    Charge un fichier INP EPANET avec WNTR et lance la simulation hydraulique.

    `moteur` : "epanet" (moteur EPANET embarqué par WNTR, sans solveur externe)
    ou "wntr" (solveur hydraulique natif WNTR). Extrait par nœud les pressions
    (mCE) et têtes (m) min/max, et par tronçon les débits (m³/s) et vitesses (m/s).

    Import différé : sans WNTR, lève une ReseauError explicite (skill indisponible).
    Niveau 4 : modèle hydraulique non calé sur site.
    """
    if not chemin_fichier or not os.path.isfile(chemin_fichier):
        raise ReseauError(f"fichier INP introuvable : {chemin_fichier!r}")
    if duree_h <= 0 or pas_h <= 0:
        raise ReseauError("duree_h et pas_h doivent être > 0")
    if moteur not in ("epanet", "wntr"):
        raise ReseauError(f"moteur inconnu : {moteur!r} (attendu 'epanet' ou 'wntr')")
    dispo = disponibilite_wntr()
    if not dispo["disponible"]:
        raise ReseauError(
            "WNTR non installé — skill eaux_epanet_modele indisponible : "
            "`pip install wntr` (voir docs/eaux-reseaux-avances.md)")

    import wntr  # import différé (pattern eaux_watertap.py)

    infos = infos_unites_inp(chemin_fichier)
    wn = wntr.network.WaterNetworkModel(chemin_fichier)
    wn.options.time.duration = int(round(duree_h * 3600.0))
    wn.options.time.hydraulic_timestep = int(round(pas_h * 3600.0))
    if moteur == "wntr":
        sim = wntr.sim.WNTRSimulator(wn)
    else:
        sim = wntr.sim.EpanetSimulator(wn)
    res = sim.run_sim()

    # Facteurs de conversion : moteur 'epanet' -> résultats dans les unités du INP ;
    # moteur 'wntr' -> résultats déjà en SI (m, m3/s).
    f_debit = infos["facteur_debit_m3_s"] if moteur == "epanet" else 1.0
    f_tete = PIED_EN_M if (moteur == "epanet" and infos["tete_en_pieds"]) else 1.0

    tetes = res.node.get("head") if hasattr(res.node, "get") else res.node["head"]
    if tetes is None:
        raise ReseauError("résultats sans tête hydraulique ('head') — version WNTR inattendue")
    debits = res.link.get("flowrate") if hasattr(res.link, "get") else res.link["flowrate"]

    noeuds: Dict[str, Any] = {}
    for node_id in tetes.columns:
        h = tetes[node_id] * f_tete  # m
        try:
            elev_m = float(wn.get_node(node_id).elevation or 0.0)
        except Exception:
            elev_m = 0.0
        p = h - elev_m  # pression en mCE
        noeuds[node_id] = {
            "cote_m": _r(elev_m, 3),
            "tete_min_m": _r(h.min(), 3),
            "tete_max_m": _r(h.max(), 3),
            "pression_min_m": _r(p.min(), 3),
            "pression_max_m": _r(p.max(), 3),
        }
    pires = sorted(noeuds.items(), key=lambda kv: (kv[1]["pression_min_m"] is None,
                                                   kv[1]["pression_min_m"]))[:10]
    pression_min_globale = min((v["pression_min_m"] for v in noeuds.values()
                                if v["pression_min_m"] is not None), default=None)

    troncons: Dict[str, Any] = {}
    for link_id in debits.columns:
        q = debits[link_id].abs() * f_debit  # m3/s
        diam_m = 0.0
        try:
            diam_m = float(getattr(wn.get_link(link_id), "diameter", 0.0) or 0.0)
        except Exception:
            pass
        aire = math.pi * (diam_m / 2.0) ** 2 if diam_m > 0 else 0.0
        v = q / aire if aire > 0 else None
        troncons[link_id] = {
            "debit_max_m3_s": _r(q.max(), 9),
            "debit_moyen_m3_s": _r(q.mean(), 9),
            "vitesse_max_m_s": _r(v.max(), 4) if v is not None else None,
        }
    debit_max_globale = max((v["debit_max_m3_s"] for v in troncons.values()
                             if v["debit_max_m3_s"] is not None), default=None)
    troncon_debit_max = max(troncons, key=lambda k: troncons[k]["debit_max_m3_s"] or 0.0) \
        if troncons else None

    demande_max_m3_h = None
    if hasattr(res.node, "get") and res.node.get("demand") is not None:
        d = res.node["demand"] * f_debit
        demande_max_m3_h = _r(float(d.sum(axis=1).max()) * 3600.0, 3)

    return {
        "modele": f"WNTR {dispo['version']} / moteur {moteur}",
        "fichier_inp": chemin_fichier,
        "moteur": moteur,
        "duree_h": duree_h,
        "pas_h": pas_h,
        "unite_debit_inp": infos["unite_debit_inp"],
        "unites": {"pression_m": "mCE", "tete_m": "m", "cote_m": "m",
                   "debit_m3_s": "m³/s", "vitesse_m_s": "m/s", "demande_m3_h": "m³/h"},
        "nb_noeuds": len(noeuds),
        "nb_troncons": len(troncons),
        "pression_min_globale_m": pression_min_globale,
        "pression_max_globale_m": _r(max((v["pression_max_m"] for v in noeuds.values()
                                           if v["pression_max_m"] is not None), default=None), 3),
        "noeud_pression_min": pires[0][0] if pires else None,
        "debit_max_globale_m3_s": debit_max_globale,
        "troncon_debit_max": troncon_debit_max,
        "demande_max_m3_h": demande_max_m3_h,
        "pires_noeuds_pression": [{"noeud": nid, **stats} for nid, stats in pires],
        "troncons_debit_max": [{"troncon": tid, **stats}
                               for tid, stats in sorted(
                                   troncons.items(),
                                   key=lambda kv: kv[1]["debit_max_m3_s"] or 0.0,
                                   reverse=True)[:10]],
        "confiance_suggeree": 4,
        "warnings": ["modèle hydraulique non calé sur site (niveau 4) — caler sur des "
                     "mesures de pression/débit avant toute décision d'investissement"],
        "sources": [f"wntr {dispo['version']} (moteur {moteur})", f"fichier INP {chemin_fichier}",
                    "conversion unités INP -> SI (tables FACTEURS_DEBIT_M3_S / PIED_EN_M)"],
    }
