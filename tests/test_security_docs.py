"""Tests C21 : documents de sécurité présents et complets.

Vérifie SECURITY.md (racine + miroir .github), le modèle de menace
(docs/securite/modele-de-menace.md) et CONTRIBUTING.md.
"""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def _lire(rel: str) -> str:
    p = ROOT / rel
    assert p.is_file(), f"document absent : {rel}"
    return p.read_text(encoding="utf-8")


def test_security_md_racine_complet():
    txt = _lire("SECURITY.md").lower()
    # Divulgation responsable : contact, délai 72 h, crédit
    assert "72 h" in txt or "72h" in txt
    assert "security/advisories" in txt  # canal privé GitHub
    assert "crédit" in txt
    # Périmètre + lien vers le modèle de menace
    assert "périmètre" in txt
    assert "modele-de-menace.md" in txt
    assert "docs/adr/0007" in txt


def test_security_md_github_miroir():
    txt = _lire(".github/SECURITY.md")
    # Le miroir pointe vers la racine
    assert "../SECURITY.md" in txt
    assert "advisories" in txt.lower()


def test_modele_de_menace_complet():
    txt = _lire("docs/securite/modele-de-menace.md").lower()
    # Actifs, adversaires, limites, procédure de divulgation
    assert "actifs" in txt
    for adversaire in ("malware local", "prompt injection", "dépendance", "exfiltration"):
        assert adversaire in txt, f"adversaire manquant : {adversaire}"
    for limite in ("accès physique", "root", "side-channel"):
        assert limite in txt, f"limite manquante : {limite}"
    assert "72 h" in txt or "72h" in txt
    assert "divulgation" in txt
    # Liens ADR-0001..0007
    for n in range(1, 8):
        assert f"adr-000{n}" in txt, f"ADR-000{n} manquant"
    # Rappel : l'AST n'est pas une frontière de sécurité
    assert "ast" in txt and "frontière" in txt


def test_contributing_complet():
    txt = _lire("CONTRIBUTING.md").lower()
    # Commandes de test exactes de la CI
    assert "python -m pytest tests/ -q -m" in txt
    assert "-n auto --dist loadscope" in txt
    assert "pip install -e .[rag,ocr,trad,dev]" in txt
    # Commits conventionnels
    assert "feat:" in txt and "fix:" in txt and "test:" in txt
    assert "co-authored-by" in txt
    # 3 à 5 good first issues mentionnées
    assert "good first issue" in txt
    assert txt.count("\n") > 20  # document substantiel, pas un stub


def test_adr_0007_sandbox_strict_present():
    txt = _lire("docs/adr/0007-sandbox-strict.md").lower()
    assert "strict" in txt
    assert "bwrap" in txt and "nsjail" in txt
    assert "job object" in txt and "sandbox-exec" in txt
    assert "fallback" in txt or "repli" in txt
    assert "opt-in" in txt and "hermes_sandbox_strict_optin" in txt
    # Rappel : l'AST n'est pas une frontière de sécurité
    assert "ast" in txt and "frontière" in txt
