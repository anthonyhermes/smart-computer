"""Harnais de non-regression CLI (chantier C7).

Reference des commandes et de leurs comportements : tout refactoring de cli.py
(ou des modules extraits) doit garder ces tests verts AVANT et APRES.
"""
import argparse
import json
import os
import subprocess
import sys

import pytest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _run_cli(*args, tmp_path):
    env = dict(os.environ)
    env["CACHE_DIR"] = str(tmp_path / "cache")
    env["BASE_DIR"] = str(tmp_path / "base")
    env.pop("HERMES_MASTER_KEY", None)
    env.pop("MISTRAL_API_KEY", None)
    env.pop("HERMES_PROFIL", None)
    return subprocess.run(
        [sys.executable, str(ROOT / "cli.py"), *args],
        capture_output=True, text=True, cwd=ROOT, env=env, timeout=120
    )


def test_compat_status(tmp_path):
    r = _run_cli("status", tmp_path=tmp_path)
    assert r.returncode == 0
    data = json.loads(r.stdout)
    assert {"ollama", "argos", "mistral", "cache"} <= set(data)


def test_compat_espaces(tmp_path):
    r = _run_cli("espaces", tmp_path=tmp_path)
    assert r.returncode == 0


def test_compat_taches_cycle(tmp_path):
    db = tmp_path / "base" / "espace_prive" / "taches" / "taches.json"
    r_add = _run_cli("taches", "add", "t1", "--db", str(db), tmp_path=tmp_path)
    assert r_add.returncode == 0
    task_id = r_add.stdout.split("[")[1].split("]")[0]
    r = _run_cli("taches", "list", "--db", str(db), tmp_path=tmp_path)
    assert r.returncode == 0 and "t1" in r.stdout
    assert _run_cli("taches", "done", task_id, "--db", str(db), tmp_path=tmp_path).returncode == 0


def test_compat_encrypt_decrypt_roundtrip(tmp_path):
    f = tmp_path / "secret.txt"
    f.write_text("contenu secret", encoding="utf-8")
    assert _run_cli("encrypt", "--fichier", str(f), tmp_path=tmp_path).returncode == 0
    enc = tmp_path / "secret.txt.enc"
    assert enc.exists()
    assert _run_cli("decrypt", "--fichier", str(enc), "--sortie", str(tmp_path / "out.txt"),
                    tmp_path=tmp_path).returncode == 0
    assert (tmp_path / "out.txt").read_text(encoding="utf-8") == "contenu secret"


def test_compat_backup_run_list(tmp_path):
    assert _run_cli("backup", "run", "--dest", str(tmp_path / "bk"), tmp_path=tmp_path).returncode == 0
    r = _run_cli("backup", "list", "--dest", str(tmp_path / "backups"), tmp_path=tmp_path)
    assert r.returncode == 0


def test_compat_kb_stats_vide(tmp_path):
    r = _run_cli("kb", "stats", tmp_path=tmp_path)
    assert r.returncode == 0
    json.loads(r.stdout)


def test_compat_help_groupe_securite(tmp_path):
    r = _run_cli("--help", tmp_path=tmp_path)
    assert r.returncode == 0
    for cmd in ("encrypt", "decrypt", "backup", "status", "taches", "kb",
                "chat", "sessions", "profil"):
        assert cmd in r.stdout


def test_compat_sessions_list_vide(tmp_path):
    # C7 : domaine sessions extrait dans cli_chat.py, interface identique
    r = _run_cli("sessions", "list", "--dir", str(tmp_path / "sessions"), tmp_path=tmp_path)
    assert r.returncode == 0, r.stderr


def test_compat_kb_parser_fonctions_importees():
    # C7 : les handlers kb sont importés dans cli.py depuis cli_kb.py
    from hermes_local import cli
    from hermes_local import cli_kb
    for nom in ("cmd_kb_add", "cmd_kb_search", "cmd_kb_ask", "cmd_kb_stats",
                "cmd_kb_list", "cmd_kb_rm", "cmd_kb_dedup", "cmd_kb_clear"):
        assert getattr(cli, nom) is getattr(cli_kb, nom)
    from hermes_local import cli_chat
    for nom in ("cmd_chat", "cmd_sessions_list", "cmd_sessions_show", "cmd_sessions_rm"):
        assert getattr(cli, nom) is getattr(cli_chat, nom)


def test_compat_profil_add_list_use(tmp_path):
    # C20 P3 : commande `profil` (création, listage, activation)
    assert _run_cli("profil", "add", "alice", tmp_path=tmp_path).returncode == 0
    r = _run_cli("profil", "list", tmp_path=tmp_path)
    assert r.returncode == 0 and "alice" in r.stdout
    assert _run_cli("profil", "use", "alice", tmp_path=tmp_path).returncode == 0
    r = _run_cli("profil", "list", "--json", tmp_path=tmp_path)
    data = json.loads(r.stdout)
    assert data["actif"] == "alice"


# ---------------------------------------------------------------------------
# lot8a (C7) : fin du découpage de cli.py — domaines extraits en cli_*.py
# ---------------------------------------------------------------------------

MODULES_LOT8A = [
    "cli_systeme", "cli_espaces", "cli_tri", "cli_taches", "cli_web", "cli_memoire",
    "cli_skills_exec", "cli_agenda", "cli_projets", "cli_contacts", "cli_vision",
    "cli_chimie_eaux", "cli_gen", "cli_mail", "cli_vault", "cli_finances",
    "cli_habitudes", "cli_journal", "cli_veille", "cli_voix", "cli_import",
    "cli_dashboard", "cli_ingest",
]


def test_compat_handlers_importes_depuis_leurs_modules():
    """lot8a : chaque handler déplacé est importé dans cli.py (identité d'objet)."""
    import importlib

    from hermes_local import cli
    for mod_name in MODULES_LOT8A:
        mod = importlib.import_module("hermes_local." + mod_name)
        assert callable(getattr(mod, "register")), mod_name
        noms = [
            n for n in dir(mod)
            if not n.startswith("__")
            and callable(getattr(mod, n))
            and getattr(getattr(mod, n), "__module__", None) == mod.__name__
            and n not in ("register", "_print_json")
        ]
        assert noms, mod_name
        for n in noms:
            assert getattr(cli, n) is getattr(mod, n), f"cli.{n} != {mod_name}.{n}"


# ---------------------------------------------------------------------------
# lot9 : domaines industriels extraits en cli_*.py (materiaux, electricite,
#        automatisme, maintenance, electromecanique)
# ---------------------------------------------------------------------------

MODULES_LOT9 = [
    "cli_materiaux", "cli_electricite", "cli_automatisme", "cli_maintenance",
    "cli_electromecanique",
]


def test_compat_handlers_lot9_importes_depuis_leurs_modules():
    """lot9 : chaque handler cmd_* des domaines industriels est importé dans cli.py (identité d'objet)."""
    import importlib

    from hermes_local import cli
    for mod_name in MODULES_LOT9:
        mod = importlib.import_module("hermes_local." + mod_name)
        assert callable(getattr(mod, "register")), mod_name
        noms = [
            n for n in dir(mod)
            if n.startswith("cmd_")
            and callable(getattr(mod, n))
            and getattr(getattr(mod, n), "__module__", None) == mod.__name__
        ]
        assert noms, mod_name
        for n in noms:
            assert getattr(cli, n) is getattr(mod, n), f"cli.{n} != {mod_name}.{n}"


# Arbre complet des commandes (280 chemins) figé avant le découpage lot8a, étendu lot9 + contexte + memoire sync + daemon + photos + feedback.
COMMANDES_ATTENDUES = [
    "addin",
    "addin manifest",
    "addin office-js",
    "addin test",
    "agenda",
    "agenda add",
    "agenda ics-export",
    "agenda ics-import",
    "agenda list",
    "agenda next",
    "agenda rm",
    "analyse",
    "automatisme",
    "automatisme capteur",
    "automatisme grafcet",
    "automatisme modbus-convert",
    "automatisme modbus-crc",
    "automatisme modbus-registres",
    "automatisme pid",
    "automatisme pid regler",
    "automatisme pid simuler",
    "automatisme schema",
    "automatisme variateur",
    "backup",
    "backup list",
    "backup restore",
    "backup run",
    "backup verify",
    "cache",
    "cache purge",
    "chat",
    "chimie",
    "chimie equilibrer",
    "chimie limitant",
    "chimie masse",
    "chimie smiles",
    "classer",
    "contacts",
    "contacts add",
    "contacts list",
    "contacts rm",
    "contacts search",
    "contexte",
    "contexte ajouter",
    "contexte compacter",
    "contexte prompt",
    "contexte stats",
    "contexte vider",
    "contexte voir",
    "daemon",
    "daemon start",
    "daemon status",
    "daemon stop",
    "dashboard",
    "dashboard hebdo",
    "dashboard now",
    "decrypt",
    "decrypt-dir",
    "diff",
    "doctor",
    "eaux",
    "eaux aeration",
    "eaux aeration-asm2d",
    "eaux bilan",
    "eaux boues",
    "eaux chaudiere",
    "eaux clarification",
    "eaux coagulation",
    "eaux comparer",
    "eaux depassement",
    "eaux digestion",
    "eaux dim",
    "eaux dose",
    "eaux echange-ions",
    "eaux gac",
    "eaux nanofiltration",
    "eaux osmose",
    "eaux tour",
    "electricite",
    "electricite batterie",
    "electricite chute",
    "electricite disjoncteur",
    "electricite icc",
    "electricite ip",
    "electricite moteur",
    "electricite neutre",
    "electricite section",
    "electricite table",
    "electromec",
    "electromec accouplement",
    "electromec moteur",
    "electromec npsh",
    "electromec point-fonctionnement",
    "electromec pompe",
    "electromec reducteur",
    "electromec similitude",
    "electromec ventilateur",
    "encrypt",
    "encrypt-dir",
    "espaces",
    "feedback",
    "feedback eval",
    "feedback historique",
    "feedback list",
    "feedback noter",
    "feedback planifier-eval",
    "feedback stats",
    "finances",
    "finances add",
    "finances budget",
    "finances import-csv",
    "finances list",
    "finances stats",
    "gen",
    "gen list",
    "gen pdf",
    "gen template",
    "grep-enc",
    "habitudes",
    "habitudes add",
    "habitudes check",
    "habitudes list",
    "habitudes stats",
    "habitudes streak",
    "import",
    "import csv",
    "import obsidian",
    "import todoist",
    "ingest",
    "init",
    "journal",
    "journal ecrire",
    "journal lire",
    "journal list",
    "kb",
    "kb add",
    "kb ask",
    "kb clear",
    "kb dedup",
    "kb graph",
    "kb graph link",
    "kb graph show",
    "kb graph stats",
    "kb list",
    "kb rm",
    "kb search",
    "kb stats",
    "key",
    "key rotate",
    "mail",
    "mail lire",
    "maintenance",
    "maintenance gmao",
    "maintenance lubrification",
    "maintenance mtbf",
    "maintenance plan",
    "maintenance preventif",
    "maintenance vibration",
    "maintenance weibull",
    "materiaux",
    "materiaux choix-filiere",
    "materiaux compat",
    "materiaux epaisseur",
    "materiaux limites",
    "materiaux poids",
    "materiaux poids profile",
    "materiaux poids tole",
    "materiaux poids tuyau",
    "memoire",
    "memoire add",
    "memoire consolider",
    "memoire forget",
    "memoire list",
    "memoire recall",
    "memoire stats",
    "memoire sync",
    "photos",
    "photos apply",
    "photos doublons",
    "photos plan",
    "photos planifier-rescan",
    "photos scan",
    "photos stats",
    "photos verifier",
    "photos visages",
    "photos visages-cluster",
    "mcp",
    "mcp executer",
    "mcp lister",
    "mcp servir",
    "mission",
    "ner",
    "notes",
    "parcours-eaux",
    "privacy",
    "profil",
    "profil add",
    "profil list",
    "profil use",
    "projets",
    "projets add",
    "projets budget",
    "projets jalon",
    "projets list",
    "projets move",
    "projets rm",
    "projets show",
    "projets task",
    "purge",
    "relecture",
    "ressources",
    "ressources bench",
    "ressources catalogue",
    "ressources modele",
    "ressources surveiller",
    "run-code",
    "scan",
    "scheduler",
    "scheduler add-echeances",
    "scheduler add-rappel",
    "scheduler add-recurrent",
    "scheduler list",
    "scheduler notifs",
    "scheduler rm",
    "scheduler run",
    "search",
    "serve",
    "sessions",
    "sessions list",
    "sessions rm",
    "sessions show",
    "skill",
    "skill pack",
    "skill verify",
    "skills",
    "skills list",
    "skills run",
    "status",
    "taches",
    "taches add",
    "taches done",
    "taches export",
    "taches extract",
    "taches list",
    "taches rm",
    "taches stats",
    "translate",
    "tri",
    "tri analyser",
    "tri attente",
    "tri categorie",
    "tri categorie add",
    "tri purger",
    "tri reclasser",
    "tri traiter",
    "tri valider",
    "vault",
    "vault add",
    "vault gen",
    "vault get",
    "vault list",
    "vault rm",
    "vault search",
    "veille",
    "veille chercher",
    "veille flux",
    "veille kb",
    "veille list",
    "veille planifier",
    "veille rm",
    "veille run",
    "veille signet",
    "veille source",
    "veille source add",
    "veille source list",
    "veille source rm",
    "veille source run",
    "veille sujet",
    "veille sujet add",
    "veille sujet list",
    "veille sujet rm",
    "vision",
    "voix",
    "voix dire",
    "voix dispo",
    "voix transcrire",
    "web",
    "web fetch",
    "web resume",
    "web search",

]


def _chemins_commandes(parser, prefix=()):
    """Parcours récursif des sous-commandes enregistrées sur le parser."""
    chemins = []
    for action in parser._actions:
        if isinstance(action, argparse._SubParsersAction):
            for nom, sp in action.choices.items():
                chemins.append(" ".join(prefix + (nom,)))
                chemins.extend(_chemins_commandes(sp, prefix + (nom,)))
    return chemins


def test_compat_arbre_commandes_complet(capsys):
    """lot8a : arbre des commandes inchangé ; chaque feuille a un handler et un --help."""
    from hermes_local import cli
    parser = cli.build_parser()
    assert sorted(_chemins_commandes(parser)) == sorted(COMMANDES_ATTENDUES)

    def feuilles(sp, prefix=()):
        subs = [a for a in sp._actions if isinstance(a, argparse._SubParsersAction)]
        if not subs:
            return [(prefix, sp)]
        out = []
        for a in subs:
            for nom, ssp in a.choices.items():
                out.extend(feuilles(ssp, prefix + (nom,)))
        return out

    for chemin, sp in feuilles(parser):
        assert "func" in sp._defaults, chemin
        with pytest.raises(SystemExit) as exc:
            parser.parse_args(list(chemin) + ["--help"])
        assert exc.value.code == 0, chemin
        capsys.readouterr()  # avale le --help


def test_compat_help_smoke_commandes_deplacees(tmp_path):
    """lot8a : smoke --help en sous-processus sur les commandes déplacées (un par module)."""
    echantillon = [
        ("status",), ("doctor",), ("ressources", "bench"), ("serve",),
        ("addin", "manifest"), ("cache", "purge"), ("purge",),
        ("init",), ("espaces",),
        ("classer",), ("tri", "valider"),
        ("taches", "add"), ("notes",),
        ("search",), ("run-code",), ("web", "fetch"),
        ("memoire", "recall"), ("scheduler", "run"),
        ("skills", "list"),
        ("agenda", "next"), ("projets", "task"), ("contacts", "search"),
        ("ner",), ("vision",),
        ("chimie", "smiles"), ("eaux", "dim"),
        ("gen", "pdf"), ("mail", "lire"),
        ("vault", "get"), ("key", "rotate"),
        ("finances", "add"), ("habitudes", "check"), ("journal", "lire"),
        ("veille", "sujet", "add"), ("voix", "dire"), ("import", "csv"),
        ("dashboard", "now"), ("relecture",), ("ingest",), ("scan",),
    ]
    for chemin in echantillon:
        r = _run_cli(*chemin, "--help", tmp_path=tmp_path)
        assert r.returncode == 0, f"{chemin}: {r.stderr}"
