"""Chantier A169-A178 — tri attente --tri/--expire-dans, purger --dry-run (existant),
valider --auto-safe, reclasser --batch, categorie rename, tri stats --par-semaine/--export,
tri regles list/export/import/suggestion."""
import json


def test_a175_stats_par_semaine(tmp_path):
    from hermes_local.knowledge.ingestion import stats_decisions
    p = tmp_path / "decisions.jsonl"
    lignes = [
        {"etat": "classe", "ts": "2026-11-25T10:00:00"},
        {"etat": "classe", "ts": "2026-11-26T10:00:00"},
        {"etat": "attente", "ts": "2026-11-18T10:00:00"},  # semaine précédente
    ]
    p.write_text("\n".join(json.dumps(l) for l in lignes) + "\n", encoding="utf-8")
    st = stats_decisions(path=p)
    assert st["total"] == 3
    assert "2026-S48" in st["par_semaine"] and st["par_semaine"]["2026-S48"] == 2
    assert st["par_semaine"]["2026-S47"] == 1


def test_a174_renommer_categorie(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri as tri_mod
    from hermes_local.core.config import Config
    base = tmp_path / "prive"
    monkeypatch.setattr(Config, "PRIVE_DIR", base)
    monkeypatch.setattr(Config, "PRO_DOCS_DIR", tmp_path / "pro")
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    (base / "Ancienne").mkdir(parents=True)
    (base / "Ancienne" / "f.txt").write_text("x")
    dst = tri_mod.renommer_categorie("prive", "Ancienne", "Nouvelle")
    assert dst == (base / "Nouvelle").resolve() or dst.name == "Nouvelle"
    assert (base / "Nouvelle" / "f.txt").exists()
    assert not (base / "Ancienne").exists()
    # traversal impossible : le résultat reste sous la base même avec '..'
    from hermes_local.core.safe_path import is_within
    dst2 = tri_mod.renommer_categorie("prive", "../../etc", "x")
    assert is_within(base, dst2)


def test_a176_regles_export_import_list(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri as tri_mod
    from hermes_local.core.config import Config
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    out = tmp_path / "regles.json"
    n = tri_mod.importer_regles.__wrapped__ if hasattr(tri_mod.importer_regles, "__wrapped__") else None
    # import via fichier
    src = tmp_path / "in.json"
    src.write_text(json.dumps([{"espace": "pro", "categorie": "SUEZ", "mots": ["suez"]}]), encoding="utf-8")
    assert tri_mod.importer_regles(src) == 1
    assert tri_mod.lister_regles()[0]["categorie"] == "SUEZ"
    assert tri_mod.exporter_regles(out) == 1
    assert json.loads(out.read_text(encoding="utf-8"))[0]["mots"] == ["suez"]


def test_a178_suggestions(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri as tri_mod
    from hermes_local.core.config import Config
    attente = tmp_path / "attente"
    attente.mkdir(parents=True)
    (attente / "doc.pdf").write_text("x")
    (attente / "doc.pdf.tri.json").write_text(json.dumps({
        "ts": "2026-11-29T10:00:00",
        "candidats": [{"axe": "theme", "espace": "pro", "categorie": "SUEZ",
                       "cible": "SUEZ", "score": 0.9, "source": "regle"}],
    }), encoding="utf-8")
    monkeypatch.setattr(Config, "TRI_ATTENTE_DIR", attente)
    sugg = tri_mod.suggestions_regles(min_score=0.5)
    assert sugg and sugg[0]["categorie"] == "SUEZ" and sugg[0]["nb"] == 1


def test_cli_attente_tri_expire_et_regles(monkeypatch, capsys, tmp_path):
    import hermes_local.cli as cli
    from hermes_local.knowledge import tri as tri_mod
    from hermes_local.core.config import Config
    attente = tmp_path / "attente"
    attente.mkdir(parents=True)
    (attente / "a.pdf").write_text("x")
    (attente / "a.pdf.tri.json").write_text(json.dumps({
        "ts": "2026-11-01T10:00:00", "age_jours": 28, "ttl_jours": 30,
        "candidats": [{"score": 0.95, "axe": "theme", "espace": "pro",
                       "categorie": "X", "cible": "X", "source": "regle"}],
    }), encoding="utf-8")
    monkeypatch.setattr(Config, "TRI_ATTENTE_DIR", attente)
    p = cli.build_parser()
    args = p.parse_args(["tri", "attente", "--expire-dans", "5", "--tri", "score", "--json"])
    assert cli.cmd_tri(args) == 0
    out = json.loads(capsys.readouterr().out)
    assert len(out) == 1  # 28j/30 -> expire dans 2j <= 5
    # regles list
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path)
    args = p.parse_args(["tri", "regles", "list", "--json"])
    assert cli.cmd_tri(args) == 0
    capsys.readouterr()
