"""Tests de la veille internet par sujets (veille.py) — aucun appel réseau réel :
requests est monkeypatché, et le garde-fou local-only est vérifié."""

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from conftest import fake_embed  # noqa: F401
from hermes_local.core.config import Config
import hermes_local.espaces.veille as veille
from hermes_local.espaces.veille import Veille, recherche_actus, recherche_documents, recherche_litterature, telecharger_document

ROOT = Path(__file__).resolve().parent.parent

ARXIV_XML = """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
  <entry>
    <id>http://arxiv.org/abs/2401.00001v1</id>
    <title>  Un article sur le RAG local  </title>
    <summary>Résumé <b>HTML</b> de l'article.</summary>
    <published>2024-01-02T00:00:00Z</published>
    <author><name>Alice Dupont</name></author>
    <author><name>Bob Martin</name></author>
    <link rel="alternate" type="text/html" href="http://arxiv.org/abs/2401.00001v1"/>
    <link title="pdf" rel="related" type="application/pdf" href="http://arxiv.org/pdf/2401.00001v1"/>
  </entry>
</feed>"""

CROSSREF_JSON = {"message": {"items": [{
    "title": ["Article Crossref sur le RAG"],
    "DOI": "10.1234/rag",
    "URL": "https://doi.org/10.1234/rag",
    "author": [{"given": "Alice", "family": "Dupont"}],
    "issued": {"date-parts": [[2024, 2, 3]]},
    "abstract": "<jats:p>Résumé JATS.</jats:p>",
    "link": [{"URL": "https://exemple.fr/article.pdf", "content-type": "application/pdf"}],
}]}}

DDG_HTML = (
    '<a class="result__a" href="https://duckduckgo.com/l/?uddg=https%3A%2F%2Fexemple.fr%2Fnews1">'
    "Une actualité sur le RAG</a>"
    '<a class="result__a" href="https://duckduckgo.com/l/?uddg=https%3A%2F%2Fexemple.fr%2Frapport.pdf">'
    "Rapport annuel RAG (PDF)</a>"
)

RSS_XML = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0"><channel><title>Flux test</title>
  <item><title>Breaking : IA locale</title><link>https://exemple.fr/breaking</link>
  <pubDate>Mon, 03 Feb 2025 10:00:00 GMT</pubDate><description>Une news du flux</description></item>
</channel></rss>"""


class _FakeResp:
    def __init__(self, content=b"", json_data=None, status=200):
        self.content = content if isinstance(content, bytes) else content.encode("utf-8")
        self.text = self.content.decode("utf-8", errors="ignore")
        self._json = json_data
        self.status_code = status

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self):
        return self._json

    def iter_content(self, chunk_size=65536):
        yield self.content


def _fake_requests(monkeypatch, get_routes=None, post_routes=None):
    import requests
    get_routes = get_routes or {}
    post_routes = post_routes or {}
    appels = {"get": [], "post": []}

    def fake_get(url, **kwargs):
        appels["get"].append(url)
        for cle, resp in get_routes.items():
            if cle in url:
                return resp
        raise RuntimeError(f"URL non mockée (get): {url}")

    def fake_post(url, **kwargs):
        appels["post"].append((url, kwargs.get("data")))
        for cle, resp in post_routes.items():
            if cle in url:
                return resp
        raise RuntimeError(f"URL non mockée (post): {url}")

    monkeypatch.setattr(requests, "get", fake_get)
    monkeypatch.setattr(requests, "post", fake_post)
    return appels


@pytest.fixture
def v(tmp_path):
    return Veille(db_path=tmp_path / "signets.json", sujets_path=tmp_path / "sujets.json",
                  sources_path=tmp_path / "sources.json")


def test_recherche_litterature_parse_arxiv_et_crossref(monkeypatch):
    _fake_requests(monkeypatch, get_routes={
        "export.arxiv.org": _FakeResp(ARXIV_XML.encode("utf-8")),
        "api.crossref.org": _FakeResp(json_data=CROSSREF_JSON),
    })
    res = recherche_litterature("rag local", max_results=10)
    assert len(res) == 2
    arxiv = next(r for r in res if r["source"] == "arxiv")
    assert arxiv["type"] == "litterature"
    assert arxiv["titre"] == "Un article sur le RAG local"
    assert arxiv["url"] == "http://arxiv.org/abs/2401.00001v1"
    assert arxiv["pdf"] == "http://arxiv.org/pdf/2401.00001v1"
    assert arxiv["auteurs"] == "Alice Dupont, Bob Martin"
    assert arxiv["date"] == "2024-01-02"
    assert "<b>" not in arxiv["resume"]
    crossref = next(r for r in res if r["source"] == "crossref")
    assert crossref["url"] == "https://doi.org/10.1234/rag"
    assert crossref["pdf"] == "https://exemple.fr/article.pdf"
    assert crossref["date"] == "2024-2-3"
    assert "jats" not in crossref["resume"]


def test_recherche_litterature_dedoublonne(monkeypatch):
    meme = {"message": {"items": [{
        "title": ["Un article sur le RAG local"], "DOI": "10.1/x",
        "URL": "https://doi.org/10.1/x", "author": [], "issued": {"date-parts": [[2024]]},
    }]}}
    _fake_requests(monkeypatch, get_routes={
        "export.arxiv.org": _FakeResp(ARXIV_XML.encode("utf-8")),
        "api.crossref.org": _FakeResp(json_data=meme),
    })
    res = recherche_litterature("rag local")
    assert len(res) == 1  # même titre côté arXiv et Crossref -> dédoublonné


def test_recherche_actus_web_et_flux_rss(monkeypatch):
    appels = _fake_requests(monkeypatch,
                            get_routes={"exemple.fr/feed.xml": _FakeResp(RSS_XML.encode("utf-8"))},
                            post_routes={"html.duckduckgo.com": _FakeResp(DDG_HTML)})
    res = recherche_actus("rag local", max_results=10, flux=["https://exemple.fr/feed.xml"])
    sources = {r["source"] for r in res}
    assert sources == {"web", "rss"}
    rss = next(r for r in res if r["source"] == "rss")
    assert rss["url"] == "https://exemple.fr/breaking"
    assert rss["type"] == "actus"
    assert all(r["type"] == "actus" for r in res)


def test_recherche_documents_filetype_pdf(monkeypatch):
    appels = _fake_requests(monkeypatch,
                            post_routes={"html.duckduckgo.com": _FakeResp(DDG_HTML)})
    res = recherche_documents("rapport rag", max_results=5)
    assert res
    assert all(r["type"] == "documents" for r in res)
    pdf = next(r for r in res if r["url"].endswith(".pdf"))
    assert pdf["pdf"] == pdf["url"]
    assert any("filetype%3Apdf" in u or "filetype:pdf" in str(d) for u, d in appels["post"])


def test_telecharger_document_ecrit_et_reutilise(monkeypatch, tmp_path):
    appels = _fake_requests(monkeypatch, get_routes={
        "exemple.fr": _FakeResp(b"%PDF-1.4 contenu factice"),
    })
    cible = telecharger_document("https://exemple.fr/docs/rapport%20final.pdf",
                                 tmp_path / "dl", max_bytes=1_000_000)
    assert cible.name == "rapport_final.pdf"
    assert cible.read_bytes() == b"%PDF-1.4 contenu factice"
    n = len(appels["get"])
    cible2 = telecharger_document("https://exemple.fr/docs/rapport%20final.pdf", tmp_path / "dl")
    assert cible2 == cible
    assert len(appels["get"]) == n  # pas de second appel réseau


def test_telecharger_document_refuse_url_invalide_et_trop_gros(monkeypatch, tmp_path):
    _fake_requests(monkeypatch, get_routes={"exemple.fr": _FakeResp(b"x" * 100)})
    with pytest.raises(ValueError, match="URL invalide"):
        telecharger_document("ftp://exemple.fr/x.pdf", tmp_path)
    with pytest.raises(ValueError, match="trop volumineux"):
        telecharger_document("https://exemple.fr/gros.pdf", tmp_path, max_bytes=10)


def test_veille_refuse_le_reseau_en_local_only(monkeypatch, tmp_path):
    monkeypatch.setattr(Config, "LOCAL_ONLY", True)
    with pytest.raises(ValueError, match="local-only"):
        recherche_litterature("x")
    with pytest.raises(ValueError, match="local-only"):
        recherche_actus("x")
    with pytest.raises(ValueError, match="local-only"):
        recherche_documents("x")
    with pytest.raises(ValueError, match="local-only"):
        telecharger_document("https://exemple.fr/a.pdf", tmp_path)
    v = Veille(db_path=tmp_path / "s.json", sujets_path=tmp_path / "sujet.json")
    s = v.ajouter_sujet("Test", ["requete test"])
    with pytest.raises(ValueError, match="local-only"):
        v.executer_sujet(s["id"])
    with pytest.raises(ValueError, match="local-only"):
        v.chercher("requete test")


def test_sujet_crud_et_persistance(v):
    with pytest.raises(ValueError, match="requête"):
        v.ajouter_sujet("Sans requête", [])
    with pytest.raises(ValueError, match="nom"):
        v.ajouter_sujet("  ", ["x"])
    s = v.ajouter_sujet("RAG local", ["rag local", "vector store"],
                       types=["litterature", "documents"], flux=["https://exemple.fr/feed.xml"],
                       tags=["ia"])
    assert s["types"] == ["litterature", "documents"]
    assert len(v.list_sujets()) == 1
    assert v.get_sujet(s["id"][:4])["id"] == s["id"]  # préfixe accepté
    v2 = Veille(db_path=v.db_path, sujets_path=v.sujets_path)
    assert len(v2.list_sujets()) == 1  # rechargé depuis le JSON
    assert v.supprimer_sujet(s["id"]) is True
    assert v.list_sujets() == []
    assert v.supprimer_sujet(s["id"]) is False


def test_executer_sujet_dedoublonne_et_telecharge(monkeypatch, v, tmp_path):
    monkeypatch.setattr(veille, "recherche_litterature", lambda q, n: [{
        "type": "litterature", "source": "arxiv", "titre": "Papier RAG", "url": "https://x.fr/p1",
        "pdf": "https://x.fr/p1.pdf", "auteurs": "A", "date": "2025-01-01", "resume": "", "requete": q}])
    monkeypatch.setattr(veille, "recherche_actus", lambda q, n, flux=None: [{
        "type": "actus", "source": "web", "titre": "News RAG", "url": "https://x.fr/n1",
        "pdf": "", "auteurs": "", "date": "", "resume": "", "requete": q}])
    monkeypatch.setattr(veille, "recherche_documents", lambda q, n: [{
        "type": "documents", "source": "web", "titre": "Rapport RAG", "url": "https://x.fr/d1.pdf",
        "pdf": "https://x.fr/d1.pdf", "auteurs": "", "date": "", "resume": "", "requete": q}])
    telecharges = []

    def fake_dl(url, dossier, max_bytes=0, timeout=30):
        p = Path(dossier) / (url.split("/")[-1])
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"PDF")
        telecharges.append(str(p))
        return p

    monkeypatch.setattr(veille, "telecharger_document", fake_dl)
    monkeypatch.setattr(veille, "DEFAULT_DOWNLOADS_DIR", tmp_path / "dl")
    s = v.ajouter_sujet("RAG", ["rag local"])
    recap = v.executer_sujet(s["id"], telecharger=True)
    assert recap["nouveaux"] == 3
    assert recap["total"] == 3
    assert len(telecharges) == 3
    assert all(r.get("fichier") for r in recap["resultats"])
    assert v.get_sujet(s["id"])["dernier_run"] is not None
    recap2 = v.executer_sujet(s["id"], telecharger=True)
    assert recap2["nouveaux"] == 0  # dédoublonné par URL au second run
    assert recap2["total"] == 3


def test_executer_sujet_ingere_dans_kb(monkeypatch, v):
    import hermes_local.knowledge.knowledge_base as knowledge_base
    ajoutes = []

    class _FakeKB:
        def __init__(self, collection=None, **kw):
            self.collection = collection

        def add_text(self, texte, source="", metadata=None):
            ajoutes.append(("text", self.collection, texte))

        def add_file(self, path, metadata=None):
            ajoutes.append(("file", self.collection, str(path)))

    monkeypatch.setattr(knowledge_base, "KnowledgeBase", _FakeKB)
    monkeypatch.setattr(veille, "recherche_actus", lambda q, n, flux=None: [{
        "type": "actus", "source": "web", "titre": "News", "url": "https://x.fr/n1",
        "pdf": "", "auteurs": "", "date": "", "resume": "résumé IA", "requete": q}])
    monkeypatch.setattr(veille, "recherche_litterature", lambda q, n: [])
    monkeypatch.setattr(veille, "recherche_documents", lambda q, n: [])
    s = v.ajouter_sujet("Actus", ["actus ia"], types=["actus"])
    recap = v.executer_sujet(s["id"], kb_collection="hermes_veille")
    assert recap["kb_ingeres"] == 1
    assert ajoutes[0][0] == "text" and ajoutes[0][1] == "hermes_veille"
    assert "https://x.fr/n1" in ajoutes[0][2]


def test_chercher_sans_sujet(monkeypatch, v, tmp_path):
    monkeypatch.setattr(veille, "recherche_documents", lambda q, n: [{
        "type": "documents", "source": "web", "titre": "Doc", "url": "https://x.fr/d.pdf",
        "pdf": "https://x.fr/d.pdf", "auteurs": "", "date": "", "resume": "", "requete": q}])
    monkeypatch.setattr(veille, "recherche_litterature", lambda q, n: [])
    monkeypatch.setattr(veille, "recherche_actus", lambda q, n, flux=None: [])
    monkeypatch.setattr(veille, "telecharger_document",
                        lambda url, dossier, max_bytes=0, timeout=30: Path(dossier) / "d.pdf")
    res = v.chercher("rapport ia", types=["documents"], telecharger=True, dossier=tmp_path / "dl")
    assert len(res) == 1 and res[0]["fichier"].endswith("d.pdf")
    assert v.list_sujets() == []  # rien de persisté


def test_sources_crud_et_fichier_liste_brute(tmp_path):
    """sources.json est un fichier de données éditable à la main : liste d'URLs
    ou objets acceptée, sans passer par la CLI."""
    src_file = tmp_path / "sources.json"
    src_file.write_text(json.dumps([
        "https://hand-edit.fr/rss.xml",
        {"url": "https://obj.fr/atom", "nom": "Objet", "tags": ["tech"]},
    ]), encoding="utf-8")
    v = Veille(db_path=tmp_path / "s.json", sujets_path=tmp_path / "sujet.json",
               sources_path=src_file)
    assert len(v.list_sources()) == 2
    assert v.list_sources(tag="tech")[0]["nom"] == "Objet"
    assert v.get_source("tech")["url"] == "https://obj.fr/atom"  # par tag
    s = v.ajouter_source("https://exemple.fr/feed.xml", nom="Exemple", tags=["ia"])
    assert v.get_source(s["id"][:4])["url"] == "https://exemple.fr/feed.xml"  # par préfixe d'id
    with pytest.raises(ValueError, match="invalide"):
        v.ajouter_source("pas-une-url")
    assert v.supprimer_source("ia") is True
    assert v.supprimer_source("ia") is False
    v2 = Veille(db_path=tmp_path / "s.json", sujets_path=tmp_path / "sujet.json",
                sources_path=src_file)
    assert len(v2.list_sources()) == 2  # rechargé depuis le fichier


def test_executer_sources_dedoublonne(monkeypatch, v):
    monkeypatch.setattr(veille, "fetch_flux", lambda url, max_items=10: [
        {"titre": "News A", "lien": "https://x.fr/a", "date": "2025-02-01", "resume": "ra"},
        {"titre": "News B", "lien": "https://x.fr/b", "date": "", "resume": "rb"},
    ])
    v.ajouter_source("https://x.fr/feed.xml", nom="X", tags=["ia"])
    recaps = v.executer_sources(max_items=5)
    assert recaps[0]["nouveaux"] == 2 and recaps[0]["total"] == 2
    recaps2 = v.executer_sources(max_items=5)
    assert recaps2[0]["nouveaux"] == 0 and recaps2[0]["total"] == 2  # dédoublonné par URL
    src = v.get_source("ia")
    assert src["dernier_run"] is not None
    assert all(r["type"] == "actus" and r["source"] == "rss" for r in src["resultats"])


def test_executer_sources_refuse_local_only(monkeypatch, v):
    monkeypatch.setattr(Config, "LOCAL_ONLY", True)
    v.ajouter_source("https://x.fr/feed.xml")
    with pytest.raises(ValueError, match="local-only"):
        v.executer_sources()


def test_sujet_rattache_a_une_source_par_tag(v):
    v.ajouter_source("https://x.fr/feed.xml", nom="X", tags=["ia"])
    s = v.ajouter_sujet("RAG", ["rag local"], sources=["ia"], flux=["https://direct.fr/rss"])
    assert v._flux_sujet(s) == ["https://direct.fr/rss", "https://x.fr/feed.xml"]


def test_scheduler_action_veille_quotidien(monkeypatch, tmp_path):
    from datetime import datetime
    import hermes_local.espaces.scheduler as sched_mod
    from hermes_local.espaces.scheduler import Scheduler
    assert "veille" in sched_mod.ACTIONS_RECURRENTES
    monkeypatch.setattr(veille, "fetch_flux", lambda url, max_items=10: [
        {"titre": "News", "lien": "https://x.fr/n", "date": "", "resume": "r"}])
    v = Veille()  # chemins par défaut (BASE_DIR de test via conftest)
    v.ajouter_source("https://x.fr/feed.xml", nom="X")
    sch = Scheduler(jobs_file=tmp_path / "jobs.json",
                    notifications_file=tmp_path / "notifs.jsonl")
    job = sch.add_recurrent("quotidien", "veille", {"cible": "sources"})
    notifs = sch.run_due(now=datetime(2025, 2, 3, 8, 0))
    assert any("Veille (sources)" in n["titre"] and "1 nouvel" in n["message"] for n in notifs)
    notifs2 = sch.run_due(now=datetime(2025, 2, 3, 20, 0))  # même jour : pas de re-exécution
    assert notifs2 == []
    notifs3 = sch.run_due(now=datetime(2025, 2, 4, 8, 0))  # lendemain : re-exécute, 0 nouveau
    assert any("0 nouvel" in n["message"] for n in notifs3)
    assert sch.get(job["id"])["derniere_exec"] is not None


def test_scheduler_veille_refuse_en_local_only(monkeypatch, tmp_path):
    from datetime import datetime
    from hermes_local.espaces.scheduler import Scheduler
    monkeypatch.setattr(Config, "LOCAL_ONLY", True)
    sch = Scheduler(jobs_file=tmp_path / "jobs.json",
                    notifications_file=tmp_path / "notifs.jsonl")
    sch.add_recurrent("quotidien", "veille", {"cible": "sources"})
    notifs = sch.run_due(now=datetime(2025, 2, 3, 8, 0))
    assert any("refusée" in n["titre"] and "local-only" in n["message"] for n in notifs)


def _run_cli(*args, tmp_path, extra_env=None):
    env = dict(os.environ)
    env["CACHE_DIR"] = str(tmp_path / "cache")
    env["BASE_DIR"] = str(tmp_path / "base")
    env.pop("HERMES_MASTER_KEY", None)
    env.pop("MISTRAL_API_KEY", None)
    env.pop("HERMES_LOCAL_ONLY", None)
    if extra_env:
        env.update(extra_env)
    return subprocess.run(
        [sys.executable, str(ROOT / "cli.py"), *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=ROOT, env=env, timeout=120
    )


def test_cli_veille_sujet_add_list_rm(tmp_path):
    sujets = tmp_path / "sujets.json"
    r = _run_cli("veille", "sujet", "add", "RAG local", "--requete", "rag local",
                 "--type", "litterature", "--sujets", str(sujets), tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    sid = r.stdout.split("[")[1].split("]")[0]
    r = _run_cli("veille", "sujet", "list", "--sujets", str(sujets), tmp_path=tmp_path)
    assert r.returncode == 0 and "RAG local" in r.stdout and "rag local" in r.stdout
    r = _run_cli("veille", "sujet", "list", "--json", "--sujets", str(sujets), tmp_path=tmp_path)
    data = json.loads(r.stdout)
    assert data[0]["id"] == sid and data[0]["types"] == ["litterature"]
    r = _run_cli("veille", "sujet", "rm", sid, "--sujets", str(sujets), tmp_path=tmp_path)
    assert r.returncode == 0
    r = _run_cli("veille", "sujet", "list", "--sujets", str(sujets), tmp_path=tmp_path)
    assert "Aucun sujet" in r.stdout


def test_cli_veille_run_et_chercher_refusent_local_only(tmp_path):
    sujets = tmp_path / "sujets.json"
    r = _run_cli("veille", "sujet", "add", "Test", "--requete", "x", "--sujets", str(sujets),
                 tmp_path=tmp_path)
    sid = r.stdout.split("[")[1].split("]")[0]
    r = _run_cli("veille", "run", sid, "--sujets", str(sujets), tmp_path=tmp_path,
                 extra_env={"HERMES_LOCAL_ONLY": "1"})
    assert r.returncode == 1
    assert "local-only" in r.stderr
    r = _run_cli("veille", "chercher", "test", "--sujets", str(sujets), tmp_path=tmp_path,
                 extra_env={"HERMES_LOCAL_ONLY": "1"})
    assert r.returncode == 1
    assert "local-only" in r.stderr
    r = _run_cli("veille", "run", "inconnu", "--sujets", str(sujets), tmp_path=tmp_path)
    assert r.returncode == 1 and "introuvable" in r.stderr


def test_cli_veille_source_add_list_et_planifier(tmp_path):
    jobs = tmp_path / "jobs.json"
    r = _run_cli("veille", "source", "add", "https://exemple.fr/feed.xml", "--nom", "Exemple",
                 "--tag", "ia", tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    r = _run_cli("veille", "source", "list", tmp_path=tmp_path)
    assert "Exemple" in r.stdout and "exemple.fr/feed.xml" in r.stdout
    r = _run_cli("veille", "sujet", "add", "RAG", "--requete", "rag local", "--source", "ia",
                 tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    r = _run_cli("veille", "sujet", "list", "--json", tmp_path=tmp_path)
    assert json.loads(r.stdout)[0]["sources"] == ["ia"]
    r = _run_cli("veille", "planifier", "sources", "--frequence", "quotidien", "--db", str(jobs),
                 tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr
    r = _run_cli("scheduler", "list", "--db", str(jobs), tmp_path=tmp_path)
    assert "veille" in r.stdout and "quotidien" in r.stdout
    r = _run_cli("scheduler", "run", "--db", str(jobs), tmp_path=tmp_path,
                 extra_env={"HERMES_LOCAL_ONLY": "1"})
    assert r.returncode == 0
    assert "local-only" in r.stdout  # job exécuté mais refusé par le garde-fou, notifié
    r = _run_cli("veille", "source", "run", tmp_path=tmp_path,
                 extra_env={"HERMES_LOCAL_ONLY": "1"})
    assert r.returncode == 1 and "local-only" in r.stderr
