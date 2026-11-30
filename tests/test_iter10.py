"""Tests itération 10 : ingest --rapport, kb stats taille, gen_cli_doc --check."""
import json
from pathlib import Path


def test_ingest_rapport(tmp_path, monkeypatch):
    # simule un run d'ingestion : on monkeypatch ingerer pour renvoyer 2 résultats
    import hermes_local.cli as cli
    import hermes_local.knowledge.ingestion as ing

    from hermes_local.knowledge.ingestion import ResultatTri
    r1 = ResultatTri(source="a.pdf", destination="pro/a.pdf", espace="pro", categorie="fiscal",
                     sensible=False, methode="regles", indexe=True, chiffre=False,
                     verrouille=False, erreur=None)
    r2 = ResultatTri(source="b.pdf", destination="", espace="prive", categorie="medical",
                     sensible=True, methode="ia", indexe=False, chiffre=True,
                     verrouille=False, erreur=None)
    monkeypatch.setattr(ing, "ingerer", lambda **kw: [r1, r2])

    class A:
        dossier = None
        dry_run = True
        no_index = True
        no_chiffrer = False
        no_ia = True
        collection = None
        mode_sensible = None
        json = False
        rapport = str(tmp_path / "rapport.json")

    rc = cli.cmd_ingest(A())
    assert rc == 0
    rap = json.loads((tmp_path / "rapport.json").read_text(encoding="utf-8"))
    assert rap["total"] == 2 and rap["sensibles"] == 1
    assert rap["par_espace"] == {"pro": 1, "prive": 1}
    assert rap["chiffres"] == 1 and rap["erreurs"] == 0
    assert rap["dry_run"] is True and "duree_s" in rap


def test_kb_stats_taille(tmp_path):
    from hermes_local.knowledge.knowledge_base import KnowledgeBase

    def fake_embed(t):
        return [0.1] * 4

    kb = KnowledgeBase(collection="t", persist_dir=tmp_path,
                       embedding_fn=fake_embed, backend="sqlite")
    kb.add_text("quelque chose " * 50, source="d.pdf", metadata={"file_ext": "pdf"})
    st = kb.stats()
    assert st["documents"] == 1 and st["chunks"] >= 1
    assert "taille_mo" in st and st["taille_mo"] >= 0


def test_gen_cli_doc_check(tmp_path):
    import subprocess
    import sys
    root = Path(__file__).resolve().parents[1]
    r = subprocess.run([sys.executable, str(root / "scripts" / "gen_cli_doc.py"), "--check"],
                       capture_output=True, text=True, cwd=root)
    assert r.returncode == 0, r.stdout + r.stderr  # docs/CLI.md est à jour (régénéré à l'itération)
