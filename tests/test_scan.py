"""Tests du scan disque (scan.py) et de la commande `cli scan`."""

import json
import os
import subprocess
import sys
from pathlib import Path

from config import Config

ROOT = Path(__file__).resolve().parent.parent


def _run_cli(*args, tmp_path):
    env = dict(os.environ)
    env["BASE_DIR"] = str(tmp_path / "base")
    env["CACHE_DIR"] = str(tmp_path / "cache")
    env.pop("HERMES_MASTER_KEY", None)
    env.pop("MISTRAL_API_KEY", None)
    return subprocess.run(
        [sys.executable, str(ROOT / "cli.py"), *args],
        capture_output=True, text=True, cwd=ROOT, env=env, timeout=120
    )


def _arborescence(root: Path) -> None:
    (root / "Documents").mkdir(parents=True)
    (root / "Documents" / "rapport_annuel.md").write_text(
        "# Rapport annuel\nbilan et kpi du trimestre", encoding="utf-8")
    (root / "Documents" / "releve_bancaire.txt").write_text(
        "releve bancaire du mois, solde du compte", encoding="utf-8")
    (root / "Notes").mkdir()
    (root / "Notes" / "todo.txt").write_text("- courses\n- appeler le plombier", encoding="utf-8")
    (root / "a" / "b" / "c").mkdir(parents=True)
    (root / "a" / "b" / "c" / "profond.txt").write_text("document profond", encoding="utf-8")
    (root / ".git").mkdir()
    (root / ".git" / "config.txt").write_text("x", encoding="utf-8")
    (root / "node_modules" / "pkg").mkdir(parents=True)
    (root / "node_modules" / "pkg" / "doc.md").write_text("x", encoding="utf-8")
    (root / "secret.txt.enc").write_text("gAAAAAB...", encoding="utf-8")


def _patch_config(tmp_path, monkeypatch):
    base = tmp_path / "base"
    monkeypatch.setattr(Config, "BASE_DIR", base)
    monkeypatch.setattr(Config, "SCAN_DIR", base / "scan")
    monkeypatch.setattr(Config, "SCAN_FILE", base / "scan" / "scan.json")
    monkeypatch.setattr(Config, "VECTOR_DB_DIR", base / "kb" / "vector_db")
    return base


def test_scan_trouve_classe_et_exclut(tmp_path, monkeypatch):
    import scan
    base = _patch_config(tmp_path, monkeypatch)
    (base / "espace_pro").mkdir(parents=True)
    (base / "espace_pro" / "deja_la.txt").write_text("x", encoding="utf-8")
    tree = tmp_path / "pc"
    _arborescence(tree)

    res = scan.scanner(racines=[tree], profondeur=8, verifier_kb=False)
    d = res.to_dict()
    assert d["nb_parcourus"] > 0
    noms = {f["nom"]: f for f in d["fichiers"]}

    assert noms["rapport_annuel.md"]["espace"] == "pro"
    assert noms["rapport_annuel.md"]["categorie"] == "rapports"
    assert "kb" in noms["rapport_annuel.md"]["usages"]
    assert noms["releve_bancaire.txt"]["espace"] == "prive"
    assert noms["releve_bancaire.txt"]["sensible"] is True
    assert "suivi" in noms["todo.txt"]["usages"]
    assert noms["secret.txt.enc"]["usages"] == ["chiffre"]
    assert noms["profond.txt"]["nom"] == "profond.txt"  # profondeur 3 <= 8

    # exclus : dossiers cachés, .git, node_modules, et BASE_DIR lui-même
    assert "config.txt" not in noms
    assert "doc.md" not in noms
    assert "deja_la.txt" not in noms


def test_scan_profondeur_limite(tmp_path, monkeypatch):
    import scan
    _patch_config(tmp_path, monkeypatch)
    tree = tmp_path / "pc"
    _arborescence(tree)

    res = scan.scanner(racines=[tree], profondeur=2, verifier_kb=False)
    noms = {f["nom"] for f in res.to_dict()["fichiers"]}
    assert "profond.txt" not in noms  # a/b/c/profond.txt = profondeur 3 > 2
    assert "todo.txt" in noms

    res = scan.scanner(racines=[tree], profondeur=3, verifier_kb=False)
    noms = {f["nom"] for f in res.to_dict()["fichiers"]}
    assert "profond.txt" in noms


def test_scan_filtre_extensions(tmp_path, monkeypatch):
    import scan
    _patch_config(tmp_path, monkeypatch)
    tree = tmp_path / "pc"
    _arborescence(tree)

    res = scan.scanner(racines=[tree], extensions={".md"}, verifier_kb=False)
    noms = {f["nom"] for f in res.to_dict()["fichiers"]}
    assert noms == {"rapport_annuel.md"}


def test_scan_filtre_usage(tmp_path, monkeypatch):
    import scan
    _patch_config(tmp_path, monkeypatch)
    tree = tmp_path / "pc"
    _arborescence(tree)

    res = scan.scanner(racines=[tree], usage="suivi", verifier_kb=False)
    noms = {f["nom"] for f in res.to_dict()["fichiers"]}
    assert "todo.txt" in noms
    assert "rapport_annuel.md" not in noms

    res = scan.scanner(racines=[tree], usage="chiffre", verifier_kb=False)
    assert [f["nom"] for f in res.to_dict()["fichiers"]] == ["secret.txt.enc"]


def test_scan_contenu_classe_par_texte(tmp_path, monkeypatch):
    import scan
    _patch_config(tmp_path, monkeypatch)
    tree = tmp_path / "pc"
    tree.mkdir()
    f = tree / "doc_sans_nom.txt"
    f.write_text("contrat de prestation avec clause de resiliation", encoding="utf-8")

    res = scan.scanner(racines=[tree], verifier_kb=False)
    f0 = res.to_dict()["fichiers"][0]
    assert f0["categorie"] == "autres"  # nom seul : aucun mot-cle

    res = scan.scanner(racines=[tree], contenu=True, verifier_kb=False)
    f1 = res.to_dict()["fichiers"][0]
    assert f1["espace"] == "pro" and f1["categorie"] == "contrats"
    assert "mots-cles" in f1["methode"]


def test_scan_catalogue_et_nouveaux(tmp_path, monkeypatch):
    import scan
    _patch_config(tmp_path, monkeypatch)
    tree = tmp_path / "pc"
    _arborescence(tree)

    res1 = scan.scanner(racines=[tree], verifier_kb=False)
    assert all(f["nouveau"] for f in res1.to_dict()["fichiers"])  # pas de catalogue
    chemin = scan.sauvegarder_catalog(res1)
    assert chemin == Config.SCAN_FILE and chemin.is_file()
    catalog = json.loads(chemin.read_text(encoding="utf-8"))
    assert catalog["date"] == res1.date and len(catalog["fichiers"]) == len(res1.fichiers)

    (tree / "Documents" / "nouveau_contrat.txt").write_text("contrat de bail", encoding="utf-8")
    res2 = scan.scanner(racines=[tree], nouveaux=True, verifier_kb=False)
    assert [f["nom"] for f in res2.to_dict()["fichiers"]] == ["nouveau_contrat.txt"]

    # la sauvegarde après un scan filtré fusionne : le catalogue garde tout
    scan.sauvegarder_catalog(res2)
    catalog = json.loads(Config.SCAN_FILE.read_text(encoding="utf-8"))
    assert len(catalog["fichiers"]) == len(res1.fichiers) + 1


def test_scan_deja_indexe_kb(tmp_path, monkeypatch):
    import scan
    from knowledge_base import KnowledgeBase
    from conftest import fake_embed
    base = _patch_config(tmp_path, monkeypatch)
    tree = tmp_path / "pc"
    tree.mkdir()
    f = tree / "rapport_annuel.md"
    f.write_text("rapport annuel, bilan et kpi", encoding="utf-8")

    kb = KnowledgeBase(collection="hermes_kb_pro", persist_dir=base / "kb" / "vector_db",
                       embedding_fn=fake_embed, backend="sqlite")
    kb.add_file(f, metadata={"espace": "pro"})

    res = scan.scanner(racines=[tree], verifier_kb=True)
    d = res.to_dict()
    assert d["kb_verifiee"] is True
    assert d["fichiers"][0]["deja_indexe"] is True


def test_scan_taille_max(tmp_path, monkeypatch):
    import scan
    _patch_config(tmp_path, monkeypatch)
    tree = tmp_path / "pc"
    tree.mkdir()
    (tree / "gros.md").write_text("x" * 2048, encoding="utf-8")
    (tree / "petit.md").write_text("x", encoding="utf-8")

    res = scan.scanner(racines=[tree], taille_max_mo=0.001, verifier_kb=False)  # ~1 Ko
    noms = {f["nom"] for f in res.to_dict()["fichiers"]}
    assert noms == {"petit.md"}


def test_cli_scan_json_et_catalogue(tmp_path):
    tree = tmp_path / "pc"
    _arborescence(tree)
    r = _run_cli("scan", "--dossier", str(tree), "--no-kb", "--json", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    noms = {f["nom"] for f in data["fichiers"]}
    assert "rapport_annuel.md" in noms
    assert "secret.txt.enc" in noms
    assert "config.txt" not in noms  # .git exclu
    assert data["racines"] == [str(tree)]
    assert (tmp_path / "base" / "scan" / "scan.json").is_file()


def test_cli_scan_mode_texte(tmp_path):
    tree = tmp_path / "pc"
    _arborescence(tree)
    r = _run_cli("scan", "--dossier", str(tree), "--no-kb", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert "SCAN" in r.stdout
    assert "rapport_annuel.md" in r.stdout
    assert "pro/rapports" in r.stdout
    assert "usages" in r.stdout
    assert "catalogue sauvegardé" in r.stdout


def test_cli_scan_nouveaux_incremental(tmp_path):
    tree = tmp_path / "pc"
    _arborescence(tree)
    r = _run_cli("scan", "--dossier", str(tree), "--no-kb", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr

    (tree / "Documents" / "nouveau_contrat.txt").write_text("contrat de prestation", encoding="utf-8")
    r = _run_cli("scan", "--dossier", str(tree), "--no-kb", "--nouveaux", "--json", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(r.stdout)
    assert [f["nom"] for f in data["fichiers"]] == ["nouveau_contrat.txt"]


def test_cli_scan_usage_et_ext(tmp_path):
    tree = tmp_path / "pc"
    _arborescence(tree)
    r = _run_cli("scan", "--dossier", str(tree), "--no-kb", "--usage", "suivi", "--json", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    assert [f["nom"] for f in json.loads(r.stdout)["fichiers"]] == ["todo.txt"]

    r = _run_cli("scan", "--dossier", str(tree), "--no-kb", "--ext", "md,enc", "--json", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    noms = {f["nom"] for f in json.loads(r.stdout)["fichiers"]}
    assert noms == {"rapport_annuel.md", "secret.txt.enc"}


def test_cli_scan_rapport_fichier(tmp_path):
    tree = tmp_path / "pc"
    _arborescence(tree)
    rapport = tmp_path / "rapport_scan.json"
    r = _run_cli("scan", "--dossier", str(tree), "--no-kb", "--rapport", str(rapport), tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    data = json.loads(rapport.read_text(encoding="utf-8"))
    assert data["nb_trouves"] == len(data["fichiers"]) > 0
