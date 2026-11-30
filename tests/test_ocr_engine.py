from pathlib import Path

import pytest

import hermes_local.knowledge.knowledge_base as kb
from hermes_local.core.config import Config


@pytest.fixture(autouse=True)
def _reset_engine(monkeypatch):
    monkeypatch.setattr(kb, "_rapidocr_engine", None)
    monkeypatch.setattr(Config, "OCR_CACHE", False, raising=False)  # pas de fuite de cache entre tests
    yield


def test_ocr_engine_par_defaut_rapidocr():
    assert Config.OCR_ENGINE == "rapidocr"


def test_vision_model_glm_ocr():
    assert Config.DEFAULT_MODELS["vision"] == "glm-ocr"
    assert "glm-ocr" in Config.OLLAMA_MODELS_REQUIRED


def test_dispatcher_prefere_rapidocr(monkeypatch):
    appels = []
    monkeypatch.setattr(Config, "OCR_ENGINE", "rapidocr")
    monkeypatch.setattr(kb, "_ocr_image_bytes_rapidocr",
                        lambda b: appels.append("rapidocr") or "RAPID")
    monkeypatch.setattr(kb, "_ocr_image_bytes_tesseract",
                        lambda b, lang="fra+eng": appels.append("tesseract") or "TESS")
    assert kb._ocr_image_bytes(b"img") == "RAPID"
    assert appels == ["rapidocr"]


def test_dispatcher_prefere_tesseract(monkeypatch):
    appels = []
    monkeypatch.setattr(Config, "OCR_ENGINE", "tesseract")
    monkeypatch.setattr(kb, "_ocr_image_bytes_rapidocr",
                        lambda b: appels.append("rapidocr") or "RAPID")
    monkeypatch.setattr(kb, "_ocr_image_bytes_tesseract",
                        lambda b, lang="fra+eng": appels.append("tesseract") or "TESS")
    assert kb._ocr_image_bytes(b"img") == "TESS"
    assert appels == ["tesseract"]


def test_fallback_rapidocr_vers_tesseract(monkeypatch):
    def _ko(b):
        raise RuntimeError("modèles absents")

    monkeypatch.setattr(Config, "OCR_ENGINE", "rapidocr")
    monkeypatch.setattr(kb, "_ocr_image_bytes_rapidocr", _ko)
    monkeypatch.setattr(kb, "_ocr_image_bytes_tesseract",
                        lambda b, lang="fra+eng": "TESS")
    assert kb._ocr_image_bytes(b"img") == "TESS"


def test_fallback_tesseract_vers_rapidocr(monkeypatch):
    def _ko(b, lang="fra+eng"):
        raise RuntimeError("binaire tesseract absent")

    monkeypatch.setattr(Config, "OCR_ENGINE", "tesseract")
    monkeypatch.setattr(kb, "_ocr_image_bytes_tesseract", _ko)
    monkeypatch.setattr(kb, "_ocr_image_bytes_rapidocr", lambda b: "RAPID")
    assert kb._ocr_image_bytes(b"img") == "RAPID"


def test_aucun_moteur_disponible(monkeypatch):
    def _ko(*args, **kwargs):
        raise RuntimeError("ko")

    monkeypatch.setattr(Config, "OCR_ENGINE", "rapidocr")
    monkeypatch.setattr(kb, "_ocr_image_bytes_rapidocr", _ko)
    monkeypatch.setattr(kb, "_ocr_image_bytes_tesseract", _ko)
    with pytest.raises(RuntimeError):
        kb._ocr_image_bytes(b"img")


def test_download_pack_latin_une_fois_seule(monkeypatch, tmp_path):
    import requests

    monkeypatch.setattr(Config, "OCR_MODELS_DIR", tmp_path / "ocr")
    telecharges = []

    class FakeResp:
        def raise_for_status(self):
            pass

        def iter_content(self, chunk_size):
            yield b"DATA"

    def fake_get(url, timeout, stream):
        telecharges.append(url)
        return FakeResp()

    monkeypatch.setattr(requests, "get", fake_get)
    paths = kb._download_ocr_latin_models()
    assert set(paths) == {"det_model_path", "rec_model_path", "rec_keys_path"}
    for p in paths.values():
        assert Path(p).exists()
        assert Path(p).read_bytes() == b"DATA"
    assert len(telecharges) == 3
    assert all(Config.OCR_MODELS_REPO + "/" in u for u in telecharges)
    assert any("languages/latin/rec.onnx" in u for u in telecharges)

    paths2 = kb._download_ocr_latin_models()
    assert paths2 == paths
    assert len(telecharges) == 3


def test_config_preview_max_pages():
    assert Config.OCR_PREVIEW_MAX_PAGES == 3


def test_ocr_pdf_max_pages_limite_les_pages(monkeypatch, tmp_path):
    pymupdf = pytest.importorskip("pymupdf")

    doc = pymupdf.open()
    for _ in range(5):
        doc.new_page()
    pdf = tmp_path / "scan5.pdf"
    doc.save(str(pdf))

    appels = []
    monkeypatch.setattr(kb, "_ocr_image_bytes",
                        lambda b, lang="fra+eng": appels.append(1) or "PAGE")
    assert kb.extract_text_from_file(pdf, max_pages=2) == "PAGE\nPAGE"
    assert len(appels) == 2

    appels.clear()
    kb.extract_text_from_file(pdf)
    assert len(appels) == 5


def test_texte_apercu_passe_max_pages(monkeypatch, tmp_path):
    import hermes_local.knowledge.ingestion as ingestion
    import hermes_local.knowledge.knowledge_base as knowledge_base

    vu = {}

    def fake_extract(path, max_pages=None, max_chars=None):
        vu["max_pages"] = max_pages
        vu["max_chars"] = max_chars
        return "x" * 100

    monkeypatch.setattr(knowledge_base, "extract_text_from_file", fake_extract)
    p = tmp_path / "doc.pdf"
    p.write_bytes(b"%PDF-1.4")
    assert ingestion._texte_apercu(p) == "x" * 100
    assert vu["max_pages"] == Config.OCR_PREVIEW_MAX_PAGES
    assert vu["max_chars"] == 4000  # aperçu tronqué sans lire tout le document
