"""CLI moderne Typer+Rich (domaine futur `cli_moderne`) — couche OPTIONNELLE.

L'CLI historique (cli.py, argparse) reste le point d'entrée par défaut et inchangé
(test_cli_compat fige son arbre). Ce module n'est utilisable que si l'extra `cli`
est installé :

    uv pip install -e ".[cli]"
    python -m hermes_local.cli_typer status
    python -m hermes_local.cli_typer skills list
    python -m hermes_local.cli_typer skills run eaux_bilan --params '{"debit_m3_j":100.0,"concentrations":"dco=400"}'
    python -m hermes_local.cli_typer mcp lister --intention "calage nitrification"

Sous-commandes : status, skills list/run, mcp lister/executer (sous-ensemble volontaire :
la compatibilité de l'arbre historique prime sur l'exhaustivité).
"""
import json
import sys


def _typer_ou_erreur():
    try:
        import typer
        from rich.console import Console
        return typer, Console()
    except ImportError as e:
        raise SystemExit(
            "Extra 'cli' absent : uv pip install -e \".[cli]\" "
            "(typer + rich) — ou utilisez la CLI historique : python cli.py <commande>") from e


def build_app():
    typer, console = _typer_ou_erreur()
    app = typer.Typer(help="Hermes Local — CLI moderne (optionnelle, Typer+Rich)")
    skills_app = typer.Typer(help="Registre de skills déterministes")
    mcp_app = typer.Typer(help="Façade MCP Patron A (test hors serveur)")
    app.add_typer(skills_app, name="skills")
    app.add_typer(mcp_app, name="mcp")

    @app.command()
    def status():
        """État local (ressources machine) — lecture seule."""
        from hermes_local.systeme.ressources import snapshot
        r = snapshot()
        cpu = r.get("cpu", {})
        ram = r.get("ram", {})
        disque = r.get("disque", {})
        console.print(f"[bold]CPU[/] {cpu.get('pourcent', '?')} % ({cpu.get('coeurs', '?')} cœurs)  "
                      f"[bold]RAM[/] {ram.get('pourcent_utilise', '?')} %  "
                      f"[bold]Disque[/] {disque.get('pourcent_utilise', '?')} %")

    @skills_app.command("list")
    def skills_list(json_out: bool = typer.Option(False, "--json")):
        """Lister les skills du registre."""
        from hermes_local.espaces.skills import list_skills
        skills = list_skills()
        if json_out:
            console.print_json(json.dumps(skills, ensure_ascii=False))
            return
        for s in skills:
            console.print(f"- {s['nom']} — {s['description']}")

    @skills_app.command("run")
    def skills_run(nom: str, params: str = typer.Option("{}", "--params", help="JSON des paramètres")):
        """Exécuter un skill déterministe (fiche_calcul en sortie)."""
        from hermes_local.espaces.skills import run_skill, SkillsError
        try:
            res = run_skill(nom, json.loads(params) if params.strip() else {}, allow_write=False)
        except (SkillsError, json.JSONDecodeError) as e:
            console.print(f"[red]Erreur : {e}[/red]")
            raise typer.Exit(1)
        console.print_json(json.dumps(res, ensure_ascii=False, default=str))

    @mcp_app.command("lister")
    def mcp_lister(intention: str = typer.Option("", "--intention"),
                   domaine: str = typer.Option("", "--domaine"),
                   confiance_max: int = typer.Option(4, "--confiance-max")):
        """Étage 1 du routage MCP : candidats (3-5 schémas)."""
        from hermes_local.interfaces.mcp_server import lister_skills_candidats
        r = lister_skills_candidats(intention=intention, domaine=domaine, confiance_max=confiance_max)
        for s in r["skills"]:
            console.print(f"- {s['id']} [{s['domaine']}, conf {s['confiance']}] — {s['description']}")

    @mcp_app.command("executer")
    def mcp_executer(nom: str, params: str = typer.Option("{}", "--params")):
        """Étage 2 du routage MCP : exécution + archivage SQLite + audit_id."""
        from hermes_local.interfaces.mcp_server import executer_skill_calcul, MCPFacadeError
        from hermes_local.espaces.skills import SkillsError
        try:
            res = executer_skill_calcul(nom, parametres_json=params)
        except (MCPFacadeError, SkillsError) as e:
            console.print(f"[red]Erreur : {e}[/red]")
            raise typer.Exit(1)
        console.print(f"[green]OK[/green] {res['skill']} — audit_id {res['audit_id']} "
                      f"(archivé : {res['archivee_en_base']})")

    return app


def main() -> int:
    app = build_app()
    app()
    return 0


if __name__ == "__main__":
    sys.exit(main())
