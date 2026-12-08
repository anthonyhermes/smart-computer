"""Commandes daemon (boucle autonome locale) — start/stop/status.

cli.py importe ce module et appelle register(sub) :
l'interface CLI reste identique.
"""

import json
import sys


def _print_json(obj) -> None:
    print(json.dumps(obj, indent=2, ensure_ascii=False))


def _daemon(args):
    from hermes_local.systeme.daemon import DaemonLocal
    return DaemonLocal(interval=getattr(args, "interval", None))


def cmd_daemon_start(args) -> int:
    from hermes_local.systeme.daemon import DaemonError
    d = _daemon(args)
    if getattr(args, "once", False):
        res = d.run_once()
        print(f"Tour unique : {res['notifs']} notification(s), "
              f"dernier run {res['etat']['dernier_run']}")
        return 0
    try:
        return d.start()  # boucle foreground jusqu'à SIGTERM/SIGINT
    except DaemonError as e:
        print(f"Erreur : {e}", file=sys.stderr)
        return 1


def cmd_daemon_stop(args) -> int:
    from hermes_local.systeme.daemon import DaemonLocal
    res = DaemonLocal.stop()
    if args.json:
        _print_json(res)
    else:
        print(res.get("raison", res))
    return 0 if res["ok"] else 1


def cmd_daemon_status(args) -> int:
    from hermes_local.systeme.daemon import DaemonLocal
    res = DaemonLocal.status()
    if args.json:
        _print_json(res)
    else:
        if res["en_cours"]:
            print(f"Daemon EN COURS (pid {res['pid']}) — dernier run {res['dernier_run']}, "
                  f"{res['runs']} tour(s)")
            for n in res["dernieres_notifs"]:
                print(f"  [{n.get('ts')}] {n.get('titre')} : {n.get('message')}")
        else:
            print(f"Daemon arrêté (dernier run {res['dernier_run']}, {res['runs']} tour(s) au total)")
    return 0


def register(sub) -> None:
    """Enregistre la sous-commande daemon sur le parser principal."""
    p = sub.add_parser("daemon", help="Boucle autonome locale (jobs dus du scheduler, état persisté)")
    d_sub = p.add_subparsers(dest="daemon_cmd", required=True)
    d_start = d_sub.add_parser("start", help="Démarrer la boucle (foreground, Ctrl+C pour arrêter)")
    d_start.add_argument("--interval", type=int, default=None,
                         help="Intervalle entre deux tours en secondes (défaut HERMES_DAEMON_INTERVAL_S ou 60)")
    d_start.add_argument("--once", action="store_true",
                         help="Un seul tour puis sortie (test/CI)")
    d_start.set_defaults(func=cmd_daemon_start)
    d_stop = d_sub.add_parser("stop", help="Arrêter une instance en cours (SIGTERM)")
    d_stop.add_argument("--json", action="store_true")
    d_stop.set_defaults(func=cmd_daemon_stop)
    d_status = d_sub.add_parser("status", help="État du daemon (pid, dernier run, tours)")
    d_status.add_argument("--json", action="store_true")
    d_status.set_defaults(func=cmd_daemon_status)
