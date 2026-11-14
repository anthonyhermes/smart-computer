import json

import hermes_local.espaces.taches as taches
from hermes_local.espaces.taches import TaskManager, Statut, Priorite


def _tm(tmp_path):
    return TaskManager(db_path=tmp_path / "taches.json")


def test_add_et_persistance(tmp_path):
    tm = _tm(tmp_path)
    t = tm.add("Acheter du lait", priorite="haute", echeance="2025-01-10", tags=["courses"])
    assert t.id
    tm2 = _tm(tmp_path)
    assert len(tm2.taches) == 1
    assert tm2.taches[0].titre == "Acheter du lait"
    assert tm2.taches[0].priorite == Priorite.HAUTE


def test_list_filtres_et_tri(tmp_path):
    tm = _tm(tmp_path)
    tm.add("t1", priorite="basse")
    tm.add("t2", priorite="haute", echeance="2025-01-01")
    tm.add("t3", priorite="haute", echeance="2025-02-01")
    tm.complete(tm.taches[2].id)
    a_faire = tm.list(statut="a_faire")
    assert [t.titre for t in a_faire] == ["t2", "t1"]
    toutes = tm.list()
    assert toutes[-1].titre == "t3"
    faites = tm.list(statut="faite")
    assert [t.titre for t in faites] == ["t3"]
    assert faites[0].done_at is not None


def test_get_par_prefixe(tmp_path):
    tm = _tm(tmp_path)
    t = tm.add("trouver moi")
    assert tm.get(t.id[:4]).id == t.id
    assert tm.get("zzzz") is None


def test_update(tmp_path):
    tm = _tm(tmp_path)
    t = tm.add("ancien titre")
    tm.update(t.id, titre="nouveau titre", priorite="haute")
    assert tm.get(t.id).titre == "nouveau titre"
    assert tm.get(t.id).priorite == Priorite.HAUTE


def test_delete(tmp_path):
    tm = _tm(tmp_path)
    t = tm.add("à supprimer")
    assert tm.delete(t.id) is True
    assert tm.delete(t.id) is False
    assert tm.list() == []


def test_extract_from_text_avec_ia_mockee(tmp_path, monkeypatch):
    tm = _tm(tmp_path)
    fausse_reponse = json.dumps([
        {"titre": "Envoyer le rapport", "priorite": "haute", "echeance": "2025-01-20", "tags": ["mail"]},
        {"titre": "Relire le contrat", "priorite": "moyenne", "echeance": None, "tags": []}
    ])
    monkeypatch.setattr(taches.ia_manager, "generate", lambda *a, **k: (fausse_reponse, "ollama"))
    creees = tm.extract_from_text("Compte-rendu : envoyer le rapport et relire le contrat.")
    assert len(creees) == 2
    assert creees[0].source == "extraction"
    assert creees[0].priorite == Priorite.HAUTE
    assert creees[0].echeance == "2025-01-20"


def test_extract_from_text_sans_ia(tmp_path, monkeypatch):
    tm = _tm(tmp_path)
    monkeypatch.setattr(taches.ia_manager, "generate", lambda *a, **k: (None, "unavailable"))
    assert tm.extract_from_text("quelque chose") == []


def test_export_markdown(tmp_path):
    tm = _tm(tmp_path)
    t1 = tm.add("tâche en cours", priorite="haute")
    tm.add("tâche faite")
    tm.complete(tm.taches[-1].id)
    out = tm.export_markdown(tmp_path / "out" / "taches.md")
    contenu = out.read_text(encoding="utf-8")
    assert "tâche en cours" in contenu
    assert "[ ]" in contenu
    assert "## Terminées" in contenu
    assert "~~tâche faite~~" in contenu


def test_stats(tmp_path):
    tm = _tm(tmp_path)
    tm.add("a")
    tm.add("b")
    tm.complete(tm.taches[0].id)
    stats = tm.stats()
    assert stats["total"] == 2
    assert stats["faites"] == 1
    assert stats["a_faire"] == 1


def test_statut_invalide_leve(tmp_path):
    tm = _tm(tmp_path)
    t = tm.add("x")
    import pytest
    with pytest.raises(ValueError):
        tm.set_statut(t.id, "n_importe_quoi")
