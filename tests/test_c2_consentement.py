"""Tests du lot 8c : consentement éclairé + coût estimé pour le fallback API Mistral (finition C2).

Couvre :
- refus par défaut sans consentement (aucun appel réseau) ;
- estimation de coût déterministe (estimer_cout / cout_depuis_usage) ;
- journal des décisions dans Config.LOGS_DIR/api_calls.jsonl
  et journal des appels avec coût dans Config.API_CALLS_LOG (compteur api_externe_jour) ;
- opt-in non interactif via HERMES_API_CONSENTEMENT_DONNE=1 ;
- le ban espace privé (C2) reste effectif ;
- le smoke UI Streamlit reste vert (avec la case consentement).
"""

import builtins
import json
import sqlite3

import pytest

from hermes_local.core.config import Config
from hermes_local.core.consentement import (
    PRIX_DEFAUT,
    TABLE_PRIX,
    chemin_journal_consentement,
    consentement_donne_env,
    cout_api_stats,
    cout_depuis_usage,
    decisions_consentement,
    demander_consentement,
    estimer_cout,
)
from hermes_local.core.ia_local import IAConfig, ia_manager
from hermes_local.core.providers import MistralAPIClient


@pytest.fixture
def journaux(tmp_path, monkeypatch):
    """Redirige les deux journaux vers tmp_path et isole l'env de consentement."""
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    monkeypatch.setattr(Config, "API_CALLS_LOG", tmp_path / "veille" / "api_calls.jsonl")
    monkeypatch.delenv("HERMES_API_CONSENTEMENT_DONNE", raising=False)
    return tmp_path


def _lire_jsonl(path):
    if not path.exists():
        return []
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


class _FakeResp:
    """Réponse HTTP simulée pour requests.post."""

    def __init__(self, status_code=200, payload=None):
        self.status_code = status_code
        self._payload = payload or {}
        self.text = json.dumps(self._payload)

    def json(self):
        return self._payload


class _SpyPost:
    """Espion requests.post : enregistre les appels, renvoie une réponse fake."""

    def __init__(self, reponse):
        self.reponse = reponse
        self.calls = []

    def __call__(self, url, headers=None, json=None, timeout=None):
        self.calls.append({"url": url, "json": json})
        return self.reponse


# ---------------------------------------------------------------------------
# Estimation de coût
# ---------------------------------------------------------------------------

def test_estimer_cout_valeurs_connues():
    """Estimation déterministe : 4 cars/token + 4 tokens d'overhead par message."""
    messages = [{"role": "user", "content": "abcd"}]  # 4 cars -> 1 token + 4 overhead = 5
    est = estimer_cout(messages, "mistral-tiny", max_tokens=2048)
    assert est["tokens_entree"] == 5
    assert est["tokens_sortie"] == 5  # min(max_tokens, entree)
    assert est["tokens_estimes"] == 10
    prix = TABLE_PRIX["mistral-tiny"]
    attendu = round(5 / 1000 * prix["entree"] + 5 / 1000 * prix["sortie"], 6)
    assert est["cout_eur"] == attendu


def test_estimer_cout_sortie_bornee_par_max_tokens():
    """Sortie estimée = min(max_tokens, entrée) : un petit max_tokens réduit le coût."""
    messages = [{"role": "user", "content": "x" * 4000}]  # 1000 tokens + 4
    est = estimer_cout(messages, "mistral-tiny", max_tokens=100)
    assert est["tokens_entree"] == 1004
    assert est["tokens_sortie"] == 100
    assert est["tokens_estimes"] == 1104


def test_estimer_cout_modele_inconnu_prix_conservateur():
    """Modèle inconnu -> PRIX_DEFAUT (tarif large), jamais 0."""
    messages = [{"role": "user", "content": "abcd"}]
    est = estimer_cout(messages, "modele-inconnu-xyz")
    attendu = round(5 / 1000 * PRIX_DEFAUT["entree"] + 5 / 1000 * PRIX_DEFAUT["sortie"], 6)
    assert est["cout_eur"] == attendu
    assert est["cout_eur"] > 0


def test_cout_depuis_usage():
    usage = {"prompt_tokens": 1000, "completion_tokens": 500}
    prix = TABLE_PRIX["mistral-tiny"]
    attendu = round(1000 / 1000 * prix["entree"] + 500 / 1000 * prix["sortie"], 6)
    assert cout_depuis_usage(usage, "mistral-tiny") == attendu
    assert cout_depuis_usage({}, "mistral-tiny") is None
    assert cout_depuis_usage(None, "mistral-tiny") is None
    assert cout_depuis_usage({"prompt_tokens": 10}, "mistral-tiny") is None


# ---------------------------------------------------------------------------
# Consentement
# ---------------------------------------------------------------------------

def test_refus_par_defaut_sans_consentement(journaux, monkeypatch):
    """Réponse vide (ou 'n') -> refus ; la décision est journalisée."""
    monkeypatch.setattr(builtins, "input", lambda prompt="": "")
    ok = demander_consentement("chat_api_mistral", {"cout_eur": 0.001, "tokens_estimes": 10},
                               "détail secret", args=None)
    assert ok is False
    monkeypatch.setattr(builtins, "input", lambda prompt="": "n")
    assert demander_consentement("chat_api_mistral", 0.001, "d") is False

    entrees = _lire_jsonl(chemin_journal_consentement())
    assert len(entrees) == 2
    for e in entrees:
        assert e["action"] == "chat_api_mistral"
        assert e["autorise"] is False
        assert isinstance(e["ts"], float)
        assert "profil" in e
        assert "cout" in e
    # Jamais de contenu de prompt/détails en clair dans le journal.
    brut = chemin_journal_consentement().read_text(encoding="utf-8")
    assert "secret" not in brut


def test_consentement_accepte_si_oui(journaux, monkeypatch):
    monkeypatch.setattr(builtins, "input", lambda prompt="": "oui")
    assert demander_consentement("chat_api_mistral", 0.001, "d") is True
    entrees = _lire_jsonl(chemin_journal_consentement())
    assert entrees[-1]["autorise"] is True


def test_consentement_eof_refus(journaux, monkeypatch):
    """EOF (non interactif) -> refus, jamais d'accord implicite."""
    def _eof(prompt=""):
        raise EOFError
    monkeypatch.setattr(builtins, "input", _eof)
    assert demander_consentement("chat_api_mistral", 0.001, "d") is False


def test_consentement_args_reponses(journaux):
    """args = liste de réponses consommées dans l'ordre (mode scripté)."""
    assert demander_consentement("a", 0.1, "d", args=["non"]) is False
    assert demander_consentement("a", 0.1, "d", args=["O"]) is True
    # Liste épuisée -> refus par défaut.
    assert demander_consentement("a", 0.1, "d", args=[]) is False
    # args = callable
    assert demander_consentement("a", 0.1, "d", args=lambda p: "yes") is True


def test_env_optin_non_interactif(journaux, monkeypatch):
    """HERMES_API_CONSENTEMENT_DONNE=1 -> True sans aucun prompt."""
    monkeypatch.setenv("HERMES_API_CONSENTEMENT_DONNE", "1")
    assert consentement_donne_env() is True

    def _interdit(prompt=""):
        raise AssertionError("input ne doit pas être appelé avec l'opt-in env")

    monkeypatch.setattr(builtins, "input", _interdit)
    assert demander_consentement("chat_api_mistral", {"cout_eur": 0.002, "tokens_estimes": 20}, "d") is True
    entrees = _lire_jsonl(chemin_journal_consentement())
    assert entrees[-1]["autorise"] is True
    assert entrees[-1]["cout"] == {"cout_eur": 0.002, "tokens_estimes": 20}


def test_journal_consentement_champs(journaux, monkeypatch):
    """Le journal LOGS_DIR/api_calls.jsonl contient (action, cout, autorise, ts, profil)."""
    monkeypatch.setenv("HERMES_PROFIL", "testeur")
    monkeypatch.setattr(builtins, "input", lambda prompt="": "o")
    demander_consentement("chat_api_mistral", 0.5, "d")
    entrees = decisions_consentement()
    assert len(entrees) == 1
    e = entrees[0]
    assert set(e) >= {"action", "cout", "autorise", "ts", "profil"}
    assert e["profil"] == "testeur"
    assert e["cout"] == 0.5


# ---------------------------------------------------------------------------
# MistralAPIClient.chat : consentement avant appel + coût réel journalisé
# ---------------------------------------------------------------------------

def test_mistral_chat_refuse_sans_consentement(journaux, monkeypatch):
    """Sans consentement : aucun appel réseau, retour None, décision journalisée."""
    spy = _SpyPost(_FakeResp(200, {"choices": [{"message": {"content": "ok"}}]}))
    monkeypatch.setattr("requests.post", spy)
    monkeypatch.setattr(builtins, "input", lambda prompt="": "")  # refus par défaut
    client = MistralAPIClient(api_key="fake-key")
    rep = client.chat([{"role": "user", "content": "question"}])
    assert rep is None
    assert spy.calls == []  # RIEN n'a été envoyé
    entrees = _lire_jsonl(chemin_journal_consentement())
    assert len(entrees) == 1 and entrees[0]["autorise"] is False
    assert entrees[0]["action"] == "chat_api_mistral"
    # Pas d'appel journalisé dans le compteur api_externe_jour.
    assert _lire_jsonl(Config.API_CALLS_LOG) == []


def test_mistral_chat_autorise_cout_reel_journalise(journaux, monkeypatch):
    """Opt-in env + usage dans la réponse -> appel effectué, coût réel journalisé."""
    monkeypatch.setenv("HERMES_API_CONSENTEMENT_DONNE", "1")
    usage = {"prompt_tokens": 1000, "completion_tokens": 500}
    payload = {"choices": [{"message": {"content": "reponse"}}], "usage": usage}
    spy = _SpyPost(_FakeResp(200, payload))
    monkeypatch.setattr("requests.post", spy)

    client = MistralAPIClient(api_key="fake-key")
    messages = [{"role": "user", "content": "question pro classique"}]
    rep = client.chat(messages, model="mistral-tiny")
    assert rep == "reponse"
    assert len(spy.calls) == 1

    # Décision de consentement journalisée (autorise=True).
    decisions = _lire_jsonl(chemin_journal_consentement())
    assert len(decisions) == 1 and decisions[0]["autorise"] is True
    assert decisions[0]["cout"]["cout_eur"] > 0  # coût estimé avant l'appel

    # Appel journalisé AVEC coût réel dans Config.API_CALLS_LOG (compteur api_externe_jour).
    entrees = _lire_jsonl(Config.API_CALLS_LOG)
    assert len(entrees) == 1
    e = entrees[0]
    assert e["endpoint"] == "chat"
    assert e["model"] == "mistral-tiny"
    assert e["tokens_entree"] == 1000 and e["tokens_sortie"] == 500
    assert e["cout_eur"] == cout_depuis_usage(usage, "mistral-tiny")
    assert e["prompt_sha256"] and e["chars"] > 0
    # Jamais de contenu en clair.
    assert "question pro classique" not in json.dumps(e)

    # Le compteur avec coût reflète l'appel.
    stats = cout_api_stats(jours=1)
    assert stats["total"] == 1
    assert stats["cout_eur_total"] == cout_depuis_usage(usage, "mistral-tiny")
    assert stats["par_endpoint"] == {"chat": 1}


def test_mistral_chat_sans_usage_cout_estime(journaux, monkeypatch):
    """Pas de champ usage dans la réponse -> coût estimé journalisé à la place."""
    monkeypatch.setenv("HERMES_API_CONSENTEMENT_DONNE", "1")
    payload = {"choices": [{"message": {"content": "ok"}}]}  # pas de usage
    monkeypatch.setattr("requests.post", _SpyPost(_FakeResp(200, payload)))

    client = MistralAPIClient(api_key="fake-key")
    messages = [{"role": "user", "content": "abcd"}]
    assert client.chat(messages, model="mistral-tiny") == "ok"
    e = _lire_jsonl(Config.API_CALLS_LOG)[0]
    assert e["cout_eur"] == estimer_cout(messages, "mistral-tiny")["cout_eur"]
    assert "tokens_entree" not in e


def test_mistral_chat_sans_cle_ne_fait_rien(journaux, monkeypatch):
    """Sans clé API : retour None immédiat, aucun consentement demandé."""
    spy = _SpyPost(_FakeResp(200, {}))
    monkeypatch.setattr("requests.post", spy)

    def _interdit(prompt=""):
        raise AssertionError("pas de prompt sans clé")

    monkeypatch.setattr(builtins, "input", _interdit)
    client = MistralAPIClient(api_key=None)
    assert client.chat([{"role": "user", "content": "x"}]) is None
    assert spy.calls == []


# ---------------------------------------------------------------------------
# Ban espace privé (C2) toujours effectif
# ---------------------------------------------------------------------------

class _FakeMistral:
    def __init__(self):
        self.api_key = "fake-key"
        self.calls = []

    def is_available(self):
        return True

    def chat(self, messages, model="mistral-tiny", temperature=0.7, max_tokens=2048):
        self.calls.append(messages)
        return "reponse-mistral"


class _FakeOllamaDown:
    def is_available(self):
        return False


def test_ban_espace_prive_toujours_effectif(journaux, monkeypatch):
    """Double opt-in actif MAIS contexte sensible -> aucun appel Mistral, jamais."""
    fake = _FakeMistral()
    monkeypatch.setattr(ia_manager, "mistral", fake)
    monkeypatch.setattr(ia_manager, "ollama", _FakeOllamaDown())
    monkeypatch.setattr(IAConfig, "ALLOW_API_FALLBACK", True)
    monkeypatch.setattr(IAConfig, "LOCAL_ONLY", False)
    rep, source = ia_manager.chat([{"role": "user", "content": "données bancaires"}],
                                  sensitive=True, use_cache=False)
    assert rep is None and source == "unavailable"
    assert fake.calls == []


def test_local_only_bloque_toujours_l_api(journaux, monkeypatch):
    """HERMES_LOCAL_ONLY=1 rend l'API externe indisponible, même avec une clé valide."""
    monkeypatch.setattr(IAConfig, "LOCAL_ONLY", True)
    assert MistralAPIClient(api_key="cle-de-test").is_available() is False


# ---------------------------------------------------------------------------
# UI smoke : l'app se charge avec la case consentement (extra [ui])
# ---------------------------------------------------------------------------

def test_ui_smoke_avec_case_consentement(tmp_path, monkeypatch):
    st = pytest.importorskip("streamlit", reason="extra ui non installé")
    from streamlit.testing.v1 import AppTest
    import hermes_local.ui.app as app

    db = tmp_path / ".hermes" / "fiches_calcul.db"
    db.parent.mkdir(parents=True)
    con = sqlite3.connect(db)
    con.execute("""CREATE TABLE fiches (
        id_fiche TEXT PRIMARY KEY, horodatage TEXT, modele TEXT, confiance INTEGER,
        id_site TEXT, skill_nom TEXT, point_mesure TEXT, fiche_json TEXT NOT NULL)""")
    fiche = {"id_fiche": "t1", "horodatage": "2026-01-01T00:00:00+00:00", "modele": "test",
             "confiance": 1, "entrees": {}, "resultat": {"x": 1}, "warnings": []}
    con.execute("""INSERT INTO fiches
        (id_fiche, horodatage, modele, confiance, fiche_json, id_site, skill_nom, point_mesure)
        VALUES (?,?,?,?,?,?,?,?)""",
                ("t1", fiche["horodatage"], "test", 1, json.dumps(fiche), "S1", "test", "rejet"))
    con.commit()
    con.close()
    monkeypatch.setenv("HERMES_UI_DB", str(db))
    monkeypatch.setattr(app, "_DB", db)
    monkeypatch.setattr(Config, "LOGS_DIR", tmp_path / "logs")
    monkeypatch.setattr(Config, "API_CALLS_LOG", tmp_path / "veille" / "api_calls.jsonl")
    monkeypatch.delenv("HERMES_API_CONSENTEMENT_DONNE", raising=False)

    at = AppTest.from_file(str(app.__file__), default_timeout=30)
    at.run()
    assert not at.exception, f"exception dans l'app : {at.exception}"

    # La case consentement existe, décochée par défaut -> env non posé.
    cases = [c for c in at.sidebar.checkbox if "fallback API Mistral" in (c.label or "")]
    assert len(cases) == 1
    assert cases[0].value is False
    assert "HERMES_API_CONSENTEMENT_DONNE" not in __import__("os").environ

    # Case cochée -> opt-in posé pour la session, app toujours sans erreur.
    cases[0].set_value(True)
    at.run()
    assert not at.exception, f"exception dans l'app : {at.exception}"
    assert __import__("os").environ.get("HERMES_API_CONSENTEMENT_DONNE") == "1"
    __import__("os").environ.pop("HERMES_API_CONSENTEMENT_DONNE", None)
