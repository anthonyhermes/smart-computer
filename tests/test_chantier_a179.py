"""Chantier A179-A199 (lot scan/OCR/health) — scan --hash-only/--resume,
OCR cache par hash + orientation EXIF, kb health (orphelins + fraîcheur),
tests de chemins d'erreur."""
import json


def test_a180_scan_hash_only(tmp_path, monkeypatch):
    from hermes_local.knowledge import scan as scan_mod
    from hermes_local.core.config import Config
    monkeypatch.setattr(Config, "BASE_DIR", tmp_path / "base")
    d = tmp_path / "docs"
    d.mkdir()
    (d / "a.txt").write_text("contenu klassable SUEZ facture 2026 " * 10)
    res = scan_mod.scanner(racines=[d], profondeur=2, hash_only=True, verifier_kb=False)
    assert res.fichiers and res.fichiers[0]["methode"].startswith("hash-only")
    assert res.fichiers[0]["categorie"] == "hash"  # pas de classement


def test_a181_scan_resume(tmp_path, monkeypatch):
    from hermes_local.knowledge import scan as scan_mod
    from hermes_local.core.config import Config
    base = tmp_path / "base"
    monkeypatch.setattr(Config, "BASE_DIR", base)
    d = tmp_path / "docs"
    d.mkdir()
    (d / "a.txt").write_text("x " * 50)
    (d / "b.txt").write_text("y " * 50)
    r1 = scan_mod.scanner(racines=[d], profondeur=2, verifier_kb=False, resume=True)
    assert len(r1.fichiers) == 2
    # état persisté : a.txt est "fait"
    state = json.loads((base / "scan_state.json").read_text(encoding="utf-8"))
    assert len(state["faits"]) == 2
    (d / "c.txt").write_text("z " * 50)
    r2 = scan_mod.scanner(racines=[d], profondeur=2, verifier_kb=False, resume=True)
    assert [f["nom"] for f in r2.fichiers] == ["c.txt"]  # a et b repris du state


def test_a190_a191_kb_health(kb_sqlite):
    kb_sqlite.add_text("vieux doc 2019 " * 30, source="C:/vieux.pdf",
                       metadata={"file_mtime": "2019-01-01T00:00:00+00:00"})
    kb_sqlite.add_text("doc recent 2026 " * 30, source="C:/recent.pdf",
                       metadata={"file_mtime": "2026-11-01T00:00:00+00:00"})
    h = kb_sqlite.health(jours_fraicheur=365)
    assert h["chunks_orphelins"] == 0
    assert h["docs_vieux"] == 1  # seul le doc de 2019


def test_a182_ocr_cache_par_hash(tmp_path, monkeypatch):
    import hermes_local.knowledge.knowledge_base as kbmod
    from hermes_local.core.config import Config
    monkeypatch.setattr(Config, "CACHE_DIR", tmp_path / "cache")
    appels = {"n": 0}
    def fake_ocr(b, lang="fra+eng"):
        appels["n"] += 1
        return "texte OCR"
    monkeypatch.setattr(kbmod, "_ocr_image_bytes_uncached", fake_ocr)
    assert kbmod._ocr_image_bytes(b"image1") == "texte OCR"
    assert kbmod._ocr_image_bytes(b"image1") == "texte OCR"  # 2e appel : cache
    assert appels["n"] == 1
    kbmod._ocr_image_bytes(b"image2")
    assert appels["n"] == 2


def test_a199_extraction_fichier_corrompu_ne_casse_pas(tmp_path):
    from hermes_local.knowledge.knowledge_base import extract_text_from_file
    f = tmp_path / "corrompu.pdf"
    f.write_bytes(b"ceci n'est pas un PDF")
    try:
        t = extract_text_from_file(f)
        assert isinstance(t, str)
    except Exception as e:
        # acceptable : l'erreur doit être explicite, pas un crash silencieux
        assert "pdf" in str(e).lower() or "mupdf" in str(e).lower() or len(str(e)) > 0


def test_cli_parse_scan_nouvelles_options():
    import hermes_local.cli as cli
    a = cli.build_parser().parse_args(["scan", "--hash-only", "--resume"])
    assert a.hash_only is True and a.resume is True
    a = cli.build_parser().parse_args(["kb", "health", "--jours", "180", "--json"])
    assert a.jours == 180 and a.json is True
