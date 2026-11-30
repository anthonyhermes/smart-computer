"""Itération 10min #2 — C30 : scripts/gen_releases.py (release notes auto depuis git log)."""
import importlib.util
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _load_releases():
    spec = importlib.util.spec_from_file_location("gen_releases", ROOT / "scripts" / "gen_releases.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


def test_c30_repo_fixture_genere_markdown(tmp_path):
    mod = _load_releases()
    repo = tmp_path / "repo"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "t@t.t")
    _git(repo, "config", "user.name", "t")
    (repo / "a.txt").write_text("a", encoding="utf-8")
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "feat: première fonctionnalité")
    (repo / "b.txt").write_text("b", encoding="utf-8")
    _git(repo, "add", ".")
    _git(repo, "commit", "-q", "-m", "fix: correction bug")
    out = tmp_path / "RELEASES.md"
    rc = mod.main(["--repo", str(repo), "--out", str(out), "--max", "10"])
    assert rc == 0
    content = out.read_text(encoding="utf-8")
    assert "feat: première fonctionnalité" in content
    assert "fix: correction bug" in content
    assert "## " in content  # groupé par date


def test_c30_lire_commits_reel():
    mod = _load_releases()
    commits = mod.lire_commits(ROOT, 5)
    assert len(commits) >= 1
    assert all(len(c) == 3 for c in commits)  # (date, hash, sujet)


def test_c30_genere_sur_le_vrai_depot(tmp_path):
    mod = _load_releases()
    out = tmp_path / "RELEASES.md"
    assert mod.main(["--out", str(out), "--max", "20"]) == 0
    content = out.read_text(encoding="utf-8")
    assert "Release notes" in content and "icpe" in content.lower() or "`" in content
