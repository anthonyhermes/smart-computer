"""Connecteur ingestion exports labo (CSV/TSV Sandre, XLSX via openpyxl différé).

100 % déterministe, stdlib pour CSV. Chaîne : parsing -> mapping Sandre + conversions
d'espèces (tracées) -> eaux_coherence_analyse par campagne -> eaux_reconciliation si
couple amont/rejet -> archivage SQLite avec idempotence SHA-256 par campagne.
"""
import csv
import hashlib
import io
import json
import os
import re
import unicodedata
from typing import Any, Dict, List, Optional, Tuple


class IngestionError(Exception):
    pass


# ------------------------------------------------------- mapping Sandre
# code Sandre -> (paramètre cible skill, facteur de conversion si unité en ion moléculaire)
# Les skills attendent les espèces élémentaires : _mg_n_l, _mg_p_l
SANDRE = {
    "1314": ("dco_mg_l", 1.0),
    "1313": ("dbo5_mg_l", 1.0),
    "1305": ("mes_mg_l", 1.0),
    "1551": ("ntk_mg_l", 1.0),   # NGL
    "1319": ("ntk_mg_l", 1.0),   # NTK
    "1335": ("n_nh4_mg_l", 1 / 1.2878),   # NH4+ -> N
    "1340": ("no3_mg_l", 1 / 4.4268),     # NO3- -> N
    "1339": ("no2_mg_l", 1 / 3.2844),     # NO2- -> N
    "1350": ("ptot_mg_l", 1.0),            # P total en mg P/L
    "1433": ("po4_mg_l", 1 / 3.0662),      # PO4^3- -> P
    "1552": ("debit_m3_j", 24.0),          # m3/h -> m3/j
    "1420": ("debit_m3_j", 24.0),
}

# normalisation des libellés de points de mesure
_POINTS = {
    "entree": "amont", "brute": "amont", "amont": "amont", "influent": "amont",
    "sortie": "rejet", "traitee": "rejet", "effluent": "rejet", "rejet": "rejet", "aval": "rejet",
}

_RE_CENSURE = re.compile(r"^\s*<\s*([0-9]+(?:[.,][0-9]+)?)\s*$")


def _lire_texte(chemin: str) -> str:
    with open(chemin, "rb") as f:
        brut = f.read()
    for enc in ("utf-8-sig", "cp1252", "latin-1"):
        try:
            return brut.decode(enc)
        except UnicodeDecodeError:
            continue
    return brut.decode("latin-1", errors="replace")


def _detecter_delimiteur(ligne: str) -> str:
    for d in (";", "\t", ","):
        if d in ligne:
            return d
    return ";"


def _norm_float(s: str) -> Optional[float]:
    s = s.strip().replace("\u00a0", "").replace(",", ".")
    try:
        return float(s)
    except ValueError:
        return None


def _norm_point(label: str) -> str:
    k = unicodedata.normalize("NFKD", label or "").encode("ascii", "ignore").decode().lower().strip()
    return _POINTS.get(k, k or "amont")


def parser_export_labo(chemin: str) -> List[Dict[str, Any]]:
    """Parse un export labo long (1 ligne = 1 paramètre). Retourne les lignes normalisées.

    Colonnes attendues (noms tolérants) : code parametre / code sandre, resultat,
    unite, code remarque, point de prelevement, date prelevement.
    Détecte les valeurs censurées '< LQ' (préfixe cellule) et Code remarque Sandre = 10.
    """
    texte = _lire_texte(chemin)
    lignes = [l for l in texte.splitlines() if l.strip()]
    if not lignes:
        raise IngestionError("fichier vide")
    delim = _detecter_delimiteur(lignes[0])
    reader = csv.DictReader(io.StringIO(texte), delimiter=delim)
    if reader.fieldnames is None:
        raise IngestionError("pas d'en-tête CSV détecté")
    champs = {unicodedata.normalize("NFKD", f).encode("ascii", "ignore").decode().lower().strip(): f
              for f in reader.fieldnames}

    def col(*noms) -> Optional[str]:
        for n in noms:
            if n in champs:
                return champs[n]
        return None

    c_code = col("code parametre", "code sandre", "codeparametre", "code")
    c_res = col("resultat", "valeur", "resultat brut")
    c_unite = col("unite", "unit")
    c_rem = col("code remarque", "coderemarque", "remarque")
    c_point = col("point de prelevement", "point", "lieu")
    c_date = col("date prelevement", "date", "date de prelevement")
    if not c_code or not c_res:
        raise IngestionError(f"colonnes code/résultat introuvables dans {reader.fieldnames}")

    out = []
    for row in reader:
        code = (row.get(c_code) or "").strip()
        if code not in SANDRE:
            continue
        param, facteur = SANDRE[code]
        brut = (row.get(c_res) or "").strip()
        censure = False
        lq = None
        m = _RE_CENSURE.match(brut)
        if m:
            censure = True
            lq = _norm_float(m.group(1))
            valeur = lq  # valeur lue = LQ
        else:
            valeur = _norm_float(brut)
            # Code remarque Sandre 10 = résultat < seuil de quantification
            if (row.get(c_rem) or "").strip() == "10" and valeur is not None:
                censure = True
                lq = valeur
        if valeur is None:
            continue
        out.append({
            "code_sandre": code, "param": param, "valeur": valeur * facteur,
            "facteur_conversion": facteur, "unite_labo": (row.get(c_unite) or "").strip(),
            "censored": censure, "lq": lq * facteur if lq is not None else None,
            "point_mesure": _norm_point(row.get(c_point) or ""),
            "date": (row.get(c_date) or "").strip(),
        })
    if not out:
        raise IngestionError("aucun paramètre Sandre reconnu dans le fichier")
    return out


def _empreinte_campagne(lignes: List[Dict[str, Any]]) -> str:
    payload = json.dumps(lignes, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def ingerer_labo(chemin_fichier: str, id_site: str, forcer: str = "false") -> Dict[str, Any]:
    """Ingère un export labo : coherence_analyse par campagne + reconciliation si couple amont/rejet.

    Idempotent : empreinte SHA-256 par campagne (id_site, point_mesure, date), les campagnes
    déjà archivées sont ignorées sauf forcer=true.
    """
    from hermes_local.espaces.skills import run_skill
    from hermes_local.espaces import eaux_phase3

    lignes = parser_export_labo(chemin_fichier)
    force = str(forcer).strip().lower() in ("1", "true", "oui", "yes")

    # regroupement par campagne
    campagnes: Dict[Tuple[str, str, str], List[Dict[str, Any]]] = {}
    for l in lignes:
        campagnes.setdefault((id_site, l["point_mesure"], l["date"]), []).append(l)

    # campagnes déjà archivées (idempotence)
    con = eaux_phase3._db()
    deja = {r[0] for r in con.execute("SELECT fiche_json FROM fiches WHERE id_site=?", (id_site,))}
    con.close()
    empreintes_existantes = set()
    for fj in deja:
        try:
            f = json.loads(fj)
            h = (f.get("hypotheses") or {}).get("empreinte_campagne")
            if h:
                empreintes_existantes.add(h)
        except Exception:
            pass

    resultats = []
    id_fiches_amont: List[str] = []
    for (site, point, date), camp in sorted(campagnes.items()):
        empreinte = _empreinte_campagne(camp)
        if not force and empreinte in empreintes_existantes:
            resultats.append({"campagne": f"{site}/{point}/{date}", "statut": "deja_archivee",
                             "empreinte": empreinte[:16]})
            continue
        params = {l["param"]: l["valeur"] for l in camp}
        traces = [f"{l['param']}: code Sandre {l['code_sandre']}"
                  + (f", facteur x{l['facteur_conversion']:.4f}" if l["facteur_conversion"] != 1.0 else "")
                  + (f", < LQ {l['lq']:.4g}" if l["censored"] else "") for l in camp]
        lqs = {l["param"].removesuffix("_mg_l"): l["lq"] for l in camp if l["censored"] and l["lq"]}
        p = dict(params)
        p.update({"id_site": site, "point_mesure": point,
                  "convention_lq": "lq_2",
                  "lqs_par_parametre": ",".join(f"{k}={v}" for k, v in lqs.items()),
                  "debit_m3_j": params.get("debit_m3_j", 0.0)})
        r = run_skill("eaux_coherence_analyse", p)
        fiche = r["result"]
        fiche.setdefault("hypotheses", {})["empreinte_campagne"] = empreinte
        fiche["hypotheses"]["traces_conversion"] = traces
        fiche["hypotheses"]["source_fichier"] = os.path.basename(chemin_fichier)
        fiche["hypotheses"]["date_campagne"] = date
        eaux_phase3.archiver_fiche(json.dumps(fiche))
        id_fiches_amont.append(fiche["id_fiche"])
        resultats.append({"campagne": f"{site}/{point}/{date}", "statut": "archivee",
                         "empreinte": empreinte[:16], "id_fiche": fiche["id_fiche"],
                         "coherent": fiche["resultat"].get("coherent"),
                         "traces_lq": len(fiche["resultat"].get("traces_lq", []))})

    # reconciliation automatique si couple amont/rejet même date
    reconciliations = []
    by_date = {}
    for (site, point, date), camp in campagnes.items():
        by_date.setdefault((site, date), {})[point] = camp
    for (site, date), pts in by_date.items():
        if "amont" in pts and "rejet" in pts:
            q_amont = next((l["valeur"] for l in pts["amont"] if l["param"] == "debit_m3_j"), None)
            q_rejet = next((l["valeur"] for l in pts["rejet"] if l["param"] == "debit_m3_j"), None)
            dco_amont = next((l["valeur"] for l in pts["amont"] if l["param"] == "dco_mg_l"), 0.0)
            dco_rejet = next((l["valeur"] for l in pts["rejet"] if l["param"] == "dco_mg_l"), 0.0)
            if q_amont and q_rejet:
                r = run_skill("eaux_reconciliation", {
                    "q_mes_m3_j": q_rejet, "q_calc_m3_j": q_amont,
                    "dco_mes_mg_l": dco_rejet, "dco_calc_mg_l": dco_amont or 1.0,
                    "tol_pct": 5.0, "id_site": site, "point_mesure": "rejet"})
                eaux_phase3.archiver_fiche(json.dumps(r["result"]))
                id_fiches_amont.append(r["result"]["id_fiche"])
                reconciliations.append({"date": date, "ecart_q_pct": r["result"]["resultat"]["ecart_q_pct"],
                                        "dans_tolerance": r["result"]["resultat"]["dans_tolerance"]})

    return {"id_site": id_site, "fichier": os.path.basename(chemin_fichier),
            "lignes_parsees": len(lignes), "campagnes": resultats,
            "reconciliations": reconciliations,
            "tracabilite_amont_ids": id_fiches_amont}
