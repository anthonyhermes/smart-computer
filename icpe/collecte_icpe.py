#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Collecte des installations classées ICPE (régimes Autorisation / Enregistrement)
et de leurs documents publics (arrêtés préfectoraux, mises en demeure, etc.).

Sources (100 % publiques, aucun compte requis) :
  - API Géo (geo.api.gouv.fr)        : liste des communes d'un département
  - API Géorisques (georisques.gouv.fr/api/v1/installations_classees)
      filtre par code_insee, pagination page_size/page, champ regime,
      documentsHorsInspection[].urlFichier (PDF en téléchargement direct)

Stdlib uniquement (aucune dépendance). Reprise idempotente : un document
déjà téléchargé (même nom de fichier) n'est pas retéléchargé.

Usage :
    python collecte_icpe.py --dept 38 --sortie C:/icpe
    python collecte_icpe.py --dept 38 --sortie C:/icpe --tout          # + rapports d'inspection
    python collecte_icpe.py --dept 38 --sortie C:/icpe --max-communes 5  # test rapide

Arborescence produite :
    <sortie>/icpe_dept<XX>_index.csv     index des installations A/E (rubriques, régime, Seveso)
    <sortie>/manifest/<siret>.json       métadonnées + liste des documents par installation
    <sortie>/docs/*.pdf                  documents téléchargés
    <sortie>/collecte_icpe.log           journal d'exécution
"""

import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

GEO_API = "https://geo.api.gouv.fr/communes?codeDepartement={dept}&fields=code,nom&format=json"
GEO_RISQUES_API = "https://www.georisques.gouv.fr/api/v1/installations_classees"
PAGE_SIZE = 100
REGIMES_GARDES = {"Autorisation", "Enregistrement"}  # A et E (pas D/DC)
TYPE_DOC_INTERET = {  # documents téléchargés par défaut (hors rapports d'inspection)
    "AP d'autorisation", "AP enregistrement", "AP prescriptions complémentaires",
    "AP mise en demeure", "Arrêté de mise en demeure", "Arrêté préfectoral",
    "Fiche Seveso", "Autre",
}
TYPE_DOC_TOUT = TYPE_DOC_INTERET | {"Rapport d'inspection publiable"}
TIMEOUT = 30
RETRIES = 3


def log(msg, logfile=None):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    if logfile:
        with open(logfile, "a", encoding="utf-8") as f:
            f.write(line + "\n")


def get_json(url, logfile=None):
    last_err = None
    for attempt in range(1, RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "collecte-icpe/1.0"})
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:  # réseau, timeout, JSON
            last_err = e
            log(f"  retry {attempt}/{RETRIES} {url[:90]} -> {e}", logfile)
            time.sleep(2 * attempt)
    raise RuntimeError(f"échec GET {url}: {last_err}")


def get_file(url, dest, logfile=None):
    dest = Path(dest)
    if dest.exists() and dest.stat().st_size > 0:
        return "existe"
    tmp = dest.with_suffix(dest.suffix + ".part")
    last_err = None
    for attempt in range(1, RETRIES + 1):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "collecte-icpe/1.0"})
            with urllib.request.urlopen(req, timeout=TIMEOUT) as r, open(tmp, "wb") as f:
                while True:
                    chunk = r.read(1 << 20)
                    if not chunk:
                        break
                    f.write(chunk)
            tmp.replace(dest)
            return "ok"
        except Exception as e:
            last_err = e
            log(f"  retry {attempt}/{RETRIES} dl {url[:90]} -> {e}", logfile)
            time.sleep(2 * attempt)
    if tmp.exists():
        tmp.unlink()
    raise RuntimeError(f"échec téléchargement {url}: {last_err}")


def liste_communes(dept, logfile=None):
    data = get_json(GEO_API.format(dept=dept), logfile)
    return [(c["code"], c["nom"]) for c in data]


def sanitize(name, maxlen=120):
    name = re.sub(r'[\\/:*?"<>|]', "_", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name[:maxlen] if len(name) > maxlen else name


def installations_commune(code_insee, logfile=None):
    """Paginé sur l'API Géorisques, renvoie toutes les installations de la commune."""
    out = []
    page = 1
    while True:
        url = f"{GEO_RISQUES_API}?code_insee={code_insee}&page_size={PAGE_SIZE}&page={page}"
        data = get_json(url, logfile)
        if not isinstance(data, dict):  # réponse "null" ou inattendue
            break
        items = [i for i in (data.get("data") or []) if isinstance(i, dict)]
        out.extend(items)
        total_pages = data.get("total_pages") or 1
        if page >= total_pages or not items:
            break
        page += 1
        time.sleep(0.15)
    return out


def collecte(dept, sortie, tout=False, max_communes=None, delai=0.2):
    sortie = Path(sortie)
    docs_dir = sortie / "docs"
    manifest_dir = sortie / "manifest"
    docs_dir.mkdir(parents=True, exist_ok=True)
    manifest_dir.mkdir(parents=True, exist_ok=True)
    logfile = sortie / "collecte_icpe.log"

    types = TYPE_DOC_TOUT if tout else TYPE_DOC_INTERET
    log(f"Département {dept} -> {sortie} (tout={tout})", logfile)
    communes = liste_communes(dept, logfile)
    log(f"{len(communes)} communes dans le département {dept}", logfile)
    if max_communes:
        communes = communes[:max_communes]
        log(f"limité à {max_communes} communes (test)", logfile)

    index_path = sortie / f"icpe_dept{dept}_index.csv"
    nb_docs = nb_err = nb_inst = 0
    with open(index_path, "w", newline="", encoding="utf-8") as fcsv:
        w = csv.writer(fcsv)
        w.writerow(["siret", "codeAIOT", "raisonSociale", "adresse", "codePostal", "commune",
                    "codeInsee", "regime", "statutSeveso", "etatActivite", "rubriques", "nbDocuments"])
        for code_insee, nom_commune in communes:
            try:
                insts = installations_commune(code_insee, logfile)
            except RuntimeError as e:
                nb_err += 1
                log(f"ERREUR commune {code_insee} ({nom_commune}): {e}", logfile)
                continue
            for inst in insts:
                if not isinstance(inst, dict):
                    continue  # élément None renvoyé par l'API
                try:
                    regime = inst.get("regime") or ""
                    if regime not in REGIMES_GARDES:
                        continue  # on ne garde que A et E
                    nb_inst += 1
                    rubriques = "; ".join(
                        f"{r.get('numeroRubrique','')}|{r.get('nature','')}|{r.get('alinea','')}|"
                        f"{r.get('regimeAutoriseAlinea','')}|{r.get('quantiteTotale','')}"
                        for r in inst.get("rubriques") or [] if isinstance(r, dict)
                    )
                    docs = [d for d in (inst.get("documentsHorsInspection") or [])
                            if isinstance(d, dict) and d.get("urlFichier")
                            and (d.get("typeFichier") or "") in types]
                    if tout:
                        for insp in inst.get("inspections") or []:
                            if isinstance(insp, dict) and insp.get("fichierInspection"):
                                docs.append({"typeFichier": "Rapport d'inspection",
                                             "nomFichier": f"inspection {insp.get('dateInspection','')}",
                                             "urlFichier": insp["fichierInspection"],
                                             "dateFichier": insp.get("dateInspection", "")})
                    siret = inst.get("siret") or inst.get("codeAIOT") or "sans-siret"
                    for d in docs:
                        nom = sanitize(f"{code_insee}_{siret}_{d.get('typeFichier','doc')}_"
                                       f"{d.get('dateFichier','')}_{d.get('nomFichier','doc.pdf')}")
                        if not nom.lower().endswith(".pdf"):
                            nom += ".pdf"
                        try:
                            st = get_file(d["urlFichier"], docs_dir / nom, logfile)
                            if st == "ok":
                                nb_docs += 1
                        except RuntimeError as e:
                            nb_err += 1
                            log(f"  doc KO {nom}: {e}", logfile)
                        time.sleep(delai)
                    (manifest_dir / f"{sanitize(siret)}.json").write_text(
                        json.dumps(inst, ensure_ascii=False, indent=2), encoding="utf-8")
                    w.writerow([siret, inst.get("codeAIOT"), inst.get("raisonSociale"),
                                inst.get("adresse1"), inst.get("codePostal"), inst.get("commune"),
                                code_insee, regime, inst.get("statutSeveso"), inst.get("etatActivite"),
                                rubriques, len(docs)])
                except Exception as e:  # une installation mal formée ne fait pas crasher le département
                    nb_err += 1
                    log(f"  installation sautée (données mal formées, siret={inst.get('siret')}): {e}", logfile)
                    continue
            log(f"{code_insee} {nom_commune}: {len(insts)} installations brutes", logfile)
            time.sleep(delai)

    log(f"TERMINÉ dept {dept}: {nb_inst} installations A/E, {nb_docs} documents téléchargés, "
        f"{nb_err} erreurs. Index: {index_path}", logfile)
    return nb_inst, nb_docs, nb_err


def main():
    ap = argparse.ArgumentParser(description="Collecte ICPE (A/E) + arrêtés préfectoraux par département")
    ap.add_argument("--dept", required=True, help="code département (ex: 38)")
    ap.add_argument("--sortie", required=True, help="dossier de sortie (ex: C:/icpe)")
    ap.add_argument("--tout", action="store_true", help="inclure aussi les rapports d'inspection")
    ap.add_argument("--max-communes", type=int, default=None, help="limite de communes (test)")
    ap.add_argument("--delai", type=float, default=0.2, help="délai entre requêtes (s)")
    args = ap.parse_args()
    if len(args.dept) > 3 or not args.dept.isdigit():
        ap.error("--dept doit être un code numérique (ex: 38, 01, 2A)")
    collecte(args.dept, args.sortie, tout=args.tout, max_communes=args.max_communes, delai=args.delai)


if __name__ == "__main__":
    sys.exit(main())
