"""UI Streamlit — couche LECTURE SEULE au-dessus du moteur batch.

Ce module n'importe AUCUNE fonction de calcul interne (eaux*.py, skills handlers).
Il consomme uniquement :
- .hermes/fiches_calcul.db en lecture seule (URI SQLite mode=ro, aucun verrou d'écriture)
- skills_registry.json (descriptions, unités, niveaux de confiance)
- run_skill UNIQUEMENT pour le formulaire d'exécution rapide (barre latérale)

Lancer : streamlit run hermes_local/ui/app.py  (extra: pip install -e ".[ui]")
"""
import json
import os
import sqlite3
from pathlib import Path

_REGISTRE = Path(__file__).resolve().parent.parent / "espaces" / "skills_registry.json"
_DB = Path(os.environ.get("HERMES_UI_DB") or
           (Path(__file__).resolve().parent.parent.parent / ".hermes" / "fiches_calcul.db"))


def _charger_registre() -> dict:
    with open(_REGISTRE, encoding="utf-8") as f:
        return json.load(f)


def _db_ro() -> sqlite3.Connection:
    """Connexion lecture seule (URI mode=ro) : aucun verrou d'écriture possible."""
    if not _DB.exists():
        raise FileNotFoundError(f"base introuvable : {_DB} (archiver d'abord des fiches)")
    uri = f"file:{_DB.as_posix()}?mode=ro"
    return sqlite3.connect(uri, uri=True)


def _fiches_filtrees(id_site: str = "", point_mesure: str = "", confiance_min: int = 1,
                     limit: int = 200) -> list:
    con = _db_ro()
    where, args = ["confiance >= ?"], [confiance_min]
    if id_site:
        where.append("id_site = ?"); args.append(id_site)
    if point_mesure:
        where.append("point_mesure = ?"); args.append(point_mesure)
    args.append(limit)
    rows = con.execute(
        f"SELECT id_fiche, horodatage, modele, confiance, id_site, point_mesure, fiche_json "
        f"FROM fiches WHERE {' AND '.join(where)} ORDER BY horodatage DESC LIMIT ?", args).fetchall()
    con.close()
    out = []
    for r in rows:
        try:
            fiche = json.loads(r[6])
        except (json.JSONDecodeError, TypeError):
            fiche = {"resultat": {}, "warnings": ["fiche_json illisible"]}
        out.append({"id_fiche": r[0], "horodatage": r[1], "modele": r[2], "confiance": r[3],
                    "id_site": r[4], "point_mesure": r[5], "fiche": fiche})
    return out


def _section_consentement_api(st) -> None:
    """Case à cocher « Autoriser le fallback API Mistral » + coût estimé (lot 8c, finition C2).

    Rien n'est envoyé sans la case : l'opt-in non interactif
    (HERMES_API_CONSENTEMENT_DONNE=1, lu par core/consentement.py) n'est posé
    que si la case est cochée ; sinon il est retiré (refus par défaut).
    Le coût estimé (estimer_cout) est affiché AVANT activation.
    """
    try:
        from hermes_local.core.consentement import TABLE_PRIX, cout_api_stats, estimer_cout

        st.sidebar.markdown("---")
        st.sidebar.subheader("Fallback API Mistral")
        autorise = st.sidebar.checkbox(
            "Autoriser le fallback API Mistral",
            value=False,
            help="Dernier recours uniquement (Ollama/Argos indisponibles) et jamais en "
                 "contexte sensible. Chaque décision et chaque appel payant journalisé "
                 "(action, coût, profil) — jamais de contenu de prompt.",
        )
        # Coût estimé affiché avant activation, pour un exemple de requête (~500 tokens).
        exemple = [
            {"role": "system", "content": "Tu es un assistant concis."},
            {"role": "user", "content": "Résume le document suivant en 10 points. " + "contexte " * 60},
        ]
        est = estimer_cout(exemple, "mistral-tiny")
        st.sidebar.write(
            f"Coût estimé (exemple ~{est['tokens_estimes']} tokens, mistral-tiny) : "
            f"**{est['cout_eur']:.6f} €**"
        )
        st.sidebar.caption(
            "Tarif indicatif mistral-tiny : "
            f"{TABLE_PRIX['mistral-tiny']['entree']:.5f} € / 1k tokens en entrée, "
            f"{TABLE_PRIX['mistral-tiny']['sortie']:.5f} € / 1k tokens en sortie."
        )
        if autorise:
            os.environ["HERMES_API_CONSENTEMENT_DONNE"] = "1"
            st.sidebar.warning(
                "Consentement donné pour cette session : les appels API Mistral autorisés "
                "seront journalisés avec leur coût dans logs/api_calls.jsonl."
            )
        else:
            os.environ.pop("HERMES_API_CONSENTEMENT_DONNE", None)
            st.sidebar.caption("Aucun envoi vers api.mistral.ai sans cette case (refus par défaut).")
        try:
            stats = cout_api_stats(jours=1)
            st.sidebar.write(
                f"Appels API aujourd'hui : {stats['total']} — coût cumulé : "
                f"{stats['cout_eur_total']:.6f} €"
            )
        except Exception:
            pass
    except Exception as e:
        st.sidebar.info(f"Consentement API indisponible : {e}")


def main() -> None:
    import streamlit as st

    st.set_page_config(page_title="Hermes — Atelier Eaux", layout="wide")
    st.title("💧 Atelier Traitement des eaux — audit & exploitation")
    st.caption("Couche lecture seule : aucune logique métier côté UI, base SQLite en mode=ro.")

    registre = _charger_registre()
    onglet = st.sidebar.radio("Vue", ["Exécuter un skill", "Audit Site", "Balayages", "Suivi longitudinal", "Registre skills", "Supervision"])
    _section_consentement_api(st)

    if onglet == "Exécuter un skill":
        # Exécution d'un skill via la couche skills (jamais de SQL direct) :
        # la base reste ouverte en mode=ro côté UI ; l'archivage passe par archiver_fiche.
        from hermes_local.espaces.skills import run_skill, SkillsError
        calcul_skills = [s for s in registre["skills"] if not s.get("write")]
        choix = st.selectbox("Skill", [s["id"] for s in calcul_skills],
                             format_func=lambda i: f"{i} (conf {next(s['confiance'] for s in calcul_skills if s['id'] == i)})")
        spec = next(s for s in calcul_skills if s["id"] == choix)
        st.write(spec["description"])
        params = {}
        cols = st.columns(2)
        for i, (pname, ptype) in enumerate(spec["params"].items()):
            with cols[i % 2]:
                if ptype == "float":
                    params[pname] = st.number_input(pname, value=1.0, format="%.6f")
                elif ptype == "int":
                    params[pname] = int(st.number_input(pname, value=1, step=1))
                else:
                    params[pname] = st.text_input(pname, value="")
        if st.button("Exécuter le calcul"):
            try:
                out = run_skill(choix, params, allow_write=False)
                fiche = out["result"]
                st.success(f"OK — confiance {fiche['confiance']} — id_fiche {fiche['id_fiche']}")
                st.write("**Entrées**", fiche.get("entrees"))
                st.write("**Résultat**", fiche.get("resultat"))
                if fiche.get("warnings"):
                    st.warning(" | ".join(fiche["warnings"]))
                st.session_state["derniere_fiche"] = fiche
            except SkillsError as e:
                st.error(str(e))
        fiche = st.session_state.get("derniere_fiche")
        if fiche and st.button("Archiver cette fiche (SQLite local)"):
            import json as _json
            from hermes_local.espaces.eaux_phase3 import archiver_fiche
            r = archiver_fiche(_json.dumps(fiche, ensure_ascii=False))
            st.success(f"Archivée : {r['id_fiche']} ({r['total_fiches_en_base']} fiches en base)")
        return

    if onglet == "Registre skills":
        st.header(f"Registre v{registre['version']} — {len(registre['skills'])} skills")
        for s in registre["skills"]:
            with st.expander(f"{s['id']} — confiance {s['confiance']} ({s['domaine']})"):
                st.write(s["description"])
                st.write("Paramètres :", ", ".join(f"{k}:{v}" for k, v in s["params"].items()))
                if s.get("cas_usage"):
                    st.write("Cas d'usage :", ", ".join(s["cas_usage"]))
        return

    if not _DB.exists():
        st.info(f"Bienvenue — aucune base à {_DB} pour l'instant. "
                "Archivez des fiches (eaux_archiver) ou lancez un balayage (eaux_balayage) "
                "pour peupler l'audit.")
        return

    if onglet == "Audit Site":
        c1, c2, c3 = st.columns(3)
        id_site = c1.text_input("id_site", "")
        point = c2.text_input("point_mesure", "")
        conf_min = c3.slider("Confiance min", 1, 4, 1)
        fiches = _fiches_filtrees(id_site, point, conf_min)
        st.write(f"{len(fiches)} fiche(s)")
        for f in fiches:
            with st.expander(f"{f['modele'][:60]} — {f['horodatage']} — confiance {f['confiance']}"):
                fiche = f["fiche"]
                st.write("**Entrées**", fiche.get("entrees"))
                st.write("**Résultat**", fiche.get("resultat"))
                if fiche.get("traces_lq"):
                    st.warning("Traces < LQ : " + "; ".join(fiche["traces_lq"]))
                if fiche.get("warnings"):
                    st.error("Warnings : " + " | ".join(fiche["warnings"]))
                st.write("id_fiche :", f["id_fiche"])

    elif onglet == "Balayages":
        st.header("Explorateur de balayages (eaux_balayage)")
        fiches = _fiches_filtrees(limit=100)
        parents = [f for f in fiches if isinstance(f["fiche"].get("resultat"), dict)
                   and "tableau" in f["fiche"]["resultat"]]
        if not parents:
            st.info("Aucune fiche de balayage archivée (eaux_balayage avec archiver=true).")
            return
        choix = st.selectbox("Fiche parente", [f"{p['horodatage']} — {p['modele'][:50]}" for p in parents])
        p = parents[[f"{q['horodatage']} — {q['modele'][:50]}" for q in parents].index(choix)]
        res = p["fiche"]["resultat"]
        st.write("Bornes :", res.get("bornes"))
        tableau = res.get("tableau", [])
        st.dataframe(tableau)
        valeurs = [l["valeur"] for l in tableau]
        numerique = all(isinstance(v, (int, float)) for v in valeurs)
        if numerique:
            st.line_chart({l["valeur"]: l["metrique_cible"] for l in tableau if l["metrique_cible"] is not None})
        else:
            st.bar_chart({str(l["valeur"]): l["metrique_cible"] for l in tableau if l["metrique_cible"] is not None})

    elif onglet == "Supervision":
        # C18 : tableau de bord sante + validations en attente (lecture seule)
        try:
            from hermes_local.espaces.dashboard import metrics
            m = metrics()
            st.write("Appels API externes aujourd'hui :", m.get("api_externe_jour", {}).get("total", 0))
            st.write("Cache :", m.get("cache"))
            st.write("Taches :", m.get("taches"))
        except Exception as e:
            st.info(f"Metriques indisponibles: {e}")
        try:
            from hermes_local.core.config import Config
            attente = Config.TRI_ATTENTE_DIR
            if attente.exists():
                docs = [f for f in attente.rglob("*") if f.is_file()]
                st.write(f"{len(docs)} document(s) en attente de validation (sas tri/attente/validation/)")
            else:
                st.info("Aucun document en attente de validation.")
        except Exception as e:
            st.info(f"Sas indisponible: {e}")

    elif onglet == "Suivi longitudinal":
        c1, c2 = st.columns(2)
        id_site = c1.text_input("id_site", key="long_site")
        point = c2.text_input("point_mesure", key="long_point")
        if id_site:
            fiches = _fiches_filtrees(id_site, point, limit=500)
            st.write(f"{len(fiches)} fiches pour {id_site} / {point or 'tous points'}")
            for f in fiches:
                st.write(f"- {f['horodatage']} · confiance {f['confiance']} · {f['modele'][:60]}")


if __name__ == "__main__":
    main()
