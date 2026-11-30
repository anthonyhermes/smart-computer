"""Itération 10min #30 — C78-lite : fixture kb_sqlite partagée dans conftest.py."""


def test_c78_fixture_kb_sqlite_fonctionne(kb_sqlite):
    kb_sqlite.add_text("contrat 2024 pour 5000 € avec Alpha " * 10, source="C:/a.pdf",
                       metadata={"file_ext": "pdf"})
    assert kb_sqlite.stats()["documents"] == 1
    res = kb_sqlite.search("contrat Alpha", top_k=1)
    assert res and res[0]["source"] == "C:/a.pdf"
    # filtres A87/A88 disponibles
    assert [d["source"] for d in kb_sqlite.list_documents(ext="pdf")] == ["C:/a.pdf"]
