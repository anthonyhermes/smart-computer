from hermes_local.knowledge.knowledge_base import chunk_text


def test_texte_court_retourne_un_chunk():
    assert chunk_text("Bonjour le monde") == ["Bonjour le monde"]


def test_texte_vide():
    assert chunk_text("") == []
    assert chunk_text("   \n  ") == []


def test_decoupage_par_paragraphes():
    para1 = "a" * 500
    para2 = "b" * 500
    chunks = chunk_text(f"{para1}\n\n{para2}", chunk_size=800, overlap=100)
    assert len(chunks) == 2
    assert chunks[0] == para1
    assert chunks[1] == para2


def test_paragraphe_long_decoupe_avec_overlap():
    texte = "x" * 2000
    chunks = chunk_text(texte, chunk_size=800, overlap=100)
    assert len(chunks) >= 3
    assert all(len(c) <= 800 for c in chunks)
    assert "".join(chunks[0]) == "x" * 800


def test_aucun_chunk_ne_depasse_la_taille():
    texte = "\n\n".join(f"paragraphe {i} " + "mot " * 200 for i in range(20))
    chunks = chunk_text(texte, chunk_size=800, overlap=100)
    assert all(len(c) <= 800 for c in chunks)
    assert len(chunks) > 1
