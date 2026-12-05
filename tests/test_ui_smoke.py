"""Test fumée UI : l'app Streamlit se charge sans erreur (AppTest, sans serveur).

Skippé si streamlit n'est pas installé (extra [ui]).
"""
import json
import os
import sqlite3

import pytest

st = pytest.importorskip("streamlit", reason="extra ui non installé")


def test_app_se_charge_sans_erreur(tmp_path, monkeypatch):
    from streamlit.testing.v1 import AppTest
    import hermes_local.ui.app as app

    # base SQLite de test avec une fiche
    db = tmp_path / ".hermes" / "fiches_calcul.db"
    db.parent.mkdir(parents=True)
    con = sqlite3.connect(db)
    con.execute("""CREATE TABLE fiches (
        id_fiche TEXT PRIMARY KEY, horodatage TEXT, modele TEXT, confiance INTEGER,
        id_site TEXT, skill_nom TEXT, point_mesure TEXT, fiche_json TEXT NOT NULL)""")
    fiche = {"id_fiche": "t1", "horodatage": "2026-01-01T00:00:00+00:00", "modele": "test",
             "confiance": 1, "entrees": {}, "resultat": {"x": 1}, "warnings": []}
    con.execute("""INSERT INTO fiches
        (id_fiche, horodatage, modele, confiance, fiche_json, id_site, skill_nom, point_mesure)
        VALUES (?,?,?,?,?,?,?,?)""",
                ("t1", fiche["horodatage"], "test", 1, json.dumps(fiche), "S1", "test", "rejet"))
    con.commit()
    con.close()
    monkeypatch.setenv("HERMES_UI_DB", str(db))
    monkeypatch.setattr(app, "_DB", db)  # double protection : jamais la base locale

    at = AppTest.from_file(str(app.__file__), default_timeout=30)
    at.run()
    assert not at.exception, f"exception dans l'app : {at.exception}"
