from hermes_local.knowledge.knowledge_base import SQLiteVectorStore, cosine_similarity, text_signature
from conftest import fake_embed


def _store(tmp_path):
    return SQLiteVectorStore(tmp_path / "vs.db")


def test_add_et_search(tmp_path):
    store = _store(tmp_path)
    chunks = ["Le contrat prévoit une clause de résiliation.",
              "La facture numéro 42 est de 100 euros."]
    store.add_document("doc1", "contrat.txt", chunks,
                       [fake_embed(c) for c in chunks], {"source": "contrat.txt"})
    results = store.search(fake_embed("clause de résiliation"), top_k=1)
    assert len(results) == 1
    assert "résiliation" in results[0]["text"]
    assert results[0]["source"] == "contrat.txt"
    assert results[0]["score"] > 0.3
    autres = store.search(fake_embed("facture numéro euros"), top_k=2)
    assert autres[0]["text"].startswith("La facture")


def test_list_documents_et_count(tmp_path):
    store = _store(tmp_path)
    store.add_document("d1", "a.txt", ["alpha"], [fake_embed("alpha")], {})
    store.add_document("d2", "b.txt", ["beta", "gamma"], [fake_embed("beta"), fake_embed("gamma")], {})
    docs = store.list_documents()
    assert len(docs) == 2
    assert store.count_chunks() == 3


def test_delete_document(tmp_path):
    store = _store(tmp_path)
    store.add_document("d1", "a.txt", ["alpha"], [fake_embed("alpha")], {})
    assert store.delete_document("d1") is True
    assert store.delete_document("d1") is False
    assert store.count_chunks() == 0


def test_dedup_signatures(tmp_path):
    store = _store(tmp_path)
    texte = "le chat mange la souris dans la cuisine"
    store.add_document("d1", "a.txt", [texte], [fake_embed(texte)], {})
    store.add_document("d2", "b.txt", [texte], [fake_embed(texte)], {})
    dups = store.find_duplicate_chunk_ids(threshold=0.99)
    assert len(dups) == 1
    assert store.delete_chunks(dups) == 1
    assert store.count_chunks() == 1


def test_cosine_similarity():
    assert cosine_similarity([1, 0], [1, 0]) == 1.0
    assert cosine_similarity([1, 0], [0, 1]) == 0.0
    assert cosine_similarity([0, 0], [1, 1]) == 0.0


def test_signature_deterministe():
    assert text_signature("Bonjour monde") == text_signature("bonjour monde")
    assert text_signature("Bonjour monde") != text_signature("autre texte ici")


def test_stockage_json_pas_pickle(tmp_path):
    import json
    import sqlite3
    store = _store(tmp_path)
    store.add_document("d1", "a.txt", ["alpha beta"], [fake_embed("alpha beta")], {})
    with sqlite3.connect(tmp_path / "vs.db") as conn:
        emb_blob, sig_blob = conn.execute(
            "SELECT embedding, signature FROM chunks WHERE doc_id = 'd1'"
        ).fetchone()
    assert not emb_blob.startswith(b"\x80")  # opcode pickle, jamais utilisé
    assert json.loads(emb_blob.decode("utf-8")) == fake_embed("alpha beta")
    assert isinstance(json.loads(sig_blob.decode("utf-8")), list)


def test_blob_pickle_malveillant_non_execute(tmp_path):
    import os
    import pickle
    import sqlite3

    class _Payload:
        def __reduce__(self):
            return (os.system, (f"touch {tmp_path / 'PWNED'}",))

    store = _store(tmp_path)
    store.add_document("d1", "a.txt", ["alpha"], [fake_embed("alpha")], {})
    with sqlite3.connect(tmp_path / "vs.db") as conn:
        conn.execute(
            "INSERT INTO chunks (chunk_id, doc_id, chunk_index, text, embedding, signature) "
            "VALUES ('evil:0', 'd1', 99, 'texte', ?, ?)",
            (pickle.dumps([1.0, 2.0]), pickle.dumps(_Payload()))
        )
        conn.commit()
    results = store.search(fake_embed("alpha"), top_k=10)
    assert all(r["chunk_id"] != "evil:0" for r in results)
    assert store.find_duplicate_chunk_ids(threshold=0.99) == []
    assert not (tmp_path / "PWNED").exists()


def test_blob_malforme_rejete(tmp_path):
    import sqlite3
    store = _store(tmp_path)
    store.add_document("d1", "a.txt", ["alpha"], [fake_embed("alpha")], {})
    with sqlite3.connect(tmp_path / "vs.db") as conn:
        conn.execute(
            "INSERT INTO chunks (chunk_id, doc_id, chunk_index, text, embedding, signature) "
            "VALUES ('bad:0', 'd1', 98, 'texte', ?, ?)",
            (b"pas du json {{{", b'{"pas": "une liste"}')
        )
        conn.commit()
    results = store.search(fake_embed("alpha"), top_k=10)
    assert [r["chunk_id"] for r in results] == ["d1:0"]
    assert store.find_duplicate_chunk_ids(threshold=0.99) == []
