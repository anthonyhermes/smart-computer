"""Chantier A158-A168 — reindex --resume/--only-nouveaux (only_doc_ids),
ingest --taille-max/--ext-blacklist/--depuis, tri traiter --max/--skip-ocr."""
import json


def test_a158_reindex_only_doc_ids(kb_sqlite):
    kb_sqlite.add_text("doc alpha 2024 " * 30, source="C:/a.txt")
    kb_sqlite.add_text("doc beta 2025 " * 30, source="C:/b.txt")
    docs = kb_sqlite.list_documents()
    assert len(docs) == 2
    # ne garder qu'un seul doc : l'autre est sauté
    rap = kb_sqlite.reindex_metadonnees(dry_run=True, only_doc_ids={docs[0]["doc_id"]})
    assert rap["docs_vus"] >= 1


def test_a161_a162_a164_ingest_filtres(tmp_path, monkeypatch):
    from hermes_local.knowledge import ingestion
    # dossier avec 3 fichiers : 1 gros, 1 ext blacklistée, 1 vieux
    d = tmp_path / "input"
    d.mkdir()
    (d / "gros.bin").write_bytes(b"x" * 2_000_000)
    (d / "trace.log").write_text("log")
    vieux = d / "vieux.txt"
    vieux.write_text("vieux contenu 2020 " * 50)
    import os, time
    old = time.time() - 10 * 86400
    os.utime(vieux, (old, old))
    (d / "recent.txt").write_text("contenu recent 2026 " * 50)
    import datetime as _dt
    depuis = (_dt.datetime.now() - _dt.timedelta(days=5)).strftime("%Y-%m-%d")  # vieux(-10j) exclu, recent inclus
    monkeypatch.setattr(ingestion.Config, "TRI_INDEX_FILE", tmp_path / "reg.json")
    res = ingestion.ingerer(dossier=d, dry_run=True, indexer=False, use_ia=False,
                            taille_max_mo=1.0, ext_blacklist={".log"},
                            depuis=depuis)
    sources = [r.source for r in res]
    assert any("recent.txt" in s for s in sources)
    assert not any("gros.bin" in s for s in sources)   # trop gros
    assert not any("trace.log" in s for s in sources)   # blacklisté
    assert not any("vieux.txt" in s for s in sources)   # trop vieux


def test_a167_trier_max_fichiers(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri as tri_mod
    d = tmp_path / "input"
    d.mkdir()
    for i in range(5):
        (d / f"f{i}.txt").write_text(f"contenu du fichier {i} 2026 " * 20)
    monkeypatch.setattr(tri_mod.Config, "INGEST_DIR", d)
    monkeypatch.setattr(tri_mod.Config, "TRI_ATTENTE_DIR", tmp_path / "attente")
    monkeypatch.setattr(tri_mod.Config, "TRI_INDEX_FILE", tmp_path / "idx.json")
    monkeypatch.setattr(tri_mod.Config, "PRIVE_DIR", tmp_path / "prive")
    monkeypatch.setattr(tri_mod.Config, "PRO_DOCS_DIR", tmp_path / "pro")
    monkeypatch.setattr(tri_mod.Config, "PRIVE_VERROUILLE_DIR", tmp_path / "prive/verrouille")
    monkeypatch.setattr(tri_mod, "_acquerir_run_lock", lambda: None)
    monkeypatch.setattr(tri_mod, "_liberer_run_lock", lambda l: None)
    monkeypatch.setattr(tri_mod, "flush_index", lambda: None)
    res = tri_mod.trier(dossier=d, dry_run=True, indexer=False, use_ia=False, max_fichiers=2)
    assert len(res) == 2  # arrêt propre après 2 fichiers


def test_a168_analyser_skip_ocr(tmp_path, monkeypatch):
    from hermes_local.knowledge import tri as tri_mod
    f = tmp_path / "scan.pdf"
    f.write_bytes(b"%PDF-1.4 fake")
    monkeypatch.setattr(tri_mod.ingestion, "_texte_apercu",
                        lambda *a, **k: (_ for _ in ()).throw(AssertionError("OCR appelé")))
    res = tri_mod.analyser(f, use_ia=False, skip_ocr=True)
    assert res["fichier"] == str(f)  # classé sur le nom seul, sans lire le contenu


def test_cli_parse_ingest_et_traiter():
    import hermes_local.cli as cli
    p = cli.build_parser()
    a = p.parse_args(["ingest", "--taille-max", "50", "--ext-blacklist", ".tmp,.log", "--depuis", "2026-01-01"])
    assert a.taille_max == 50 and a.ext_blacklist == ".tmp,.log" and a.depuis == "2026-01-01"
    a = p.parse_args(["tri", "traiter", "--max", "10", "--skip-ocr"])
    assert a.max == 10 and a.skip_ocr is True
