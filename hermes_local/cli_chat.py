"""Commandes chat et sessions extraites de cli.py (chantier C7, domaine chat).

cli.py importe ces handlers : l'interface CLI reste identique.
"""

import sys

from hermes_local.core.ia_local import ia_manager


def cmd_chat(args) -> int:
    from hermes_local.espaces.memoire import MemoireManager
    from hermes_local.espaces.sessions import SessionManager, SessionError

    # Garde-fou "sujet sensible" : local-only (pas de fallback API externe),
    # pas de cache, et la session n'est PAS persistée sur disque.
    sensible = getattr(args, "sensible", False)
    if sensible:
        ia_manager.mistral.api_key = None
        print("[mode sensible : local-only, sans cache, session non persistée]", file=sys.stderr)

    messages = []
    session_id = None if sensible else args.session
    if not sensible:
        if args.new_session or not session_id:
            session = SessionManager().create(name=args.message[:40])
            session_id = session["id"]
            print(f"[session: {session_id}]", file=sys.stderr)
        else:
            try:
                messages = SessionManager().messages(session_id, roles=["system", "user", "assistant"])
            except SessionError:
                print(f"Session {session_id} introuvable, nouvelle session créée.", file=sys.stderr)
                session_id = SessionManager().create(name=args.message[:40])["id"]
                print(f"[session: {session_id}]", file=sys.stderr)

    if args.system:
        messages.insert(0, {"role": "system", "content": args.system})
    if args.memoire:
        ctx = MemoireManager().context_for(args.message)
        if ctx:
            messages.insert(0, {"role": "system", "content": ctx})
    messages.append({"role": "user", "content": args.message})

    if args.model == "auto":
        from hermes_local.systeme.ressources import choisir_modele, saturation_persistante
        args.model = choisir_modele()
        try:
            saturation_persistante()  # mesure réelle historisée (saturation permanente)
        except Exception:
            pass
        print(f"[modèle auto : {args.model}]", file=sys.stderr)

    if getattr(args, "allow_api", False):
        # Double opt-in : ce flag CLI ne suffit pas, HERMES_ALLOW_API_FALLBACK=1 est aussi requis.
        from hermes_local.core.ia_local import IAConfig
        IAConfig.ALLOW_API_FALLBACK = True
    response, source = ia_manager.chat(
        messages,
        model=args.model,
        temperature=args.temperature,
        use_cache=not args.no_cache and not sensible,
        sensitive=sensible
    )
    if response is None:
        print("Échec : aucun service disponible (Ollama arrêté, pas de clé API).", file=sys.stderr)
        return 1
    if session_id and not sensible:
        sm = SessionManager()
        sm.append(session_id, "user", args.message)
        sm.append(session_id, "assistant", response)
    from hermes_local.securite.privacy import redact_sensitive
    print(redact_sensitive(response))
    if args.verbose:
        print(f"\n[source: {source}, session: {session_id or 'sensible (non persistée)'}]", file=sys.stderr)
    return 0


def _get_sessions(args):
    from hermes_local.espaces.sessions import SessionManager
    return SessionManager(sessions_dir=getattr(args, "dir", None))


def cmd_sessions_list(args) -> int:
    for s in _get_sessions(args).list():
        print(f"[{s['id']}] {s['name'] or '-'} — {s['messages']} message(s), créé le {s['created_at']}")
    return 0


def cmd_sessions_show(args) -> int:
    msgs = _get_sessions(args).messages(args.id)
    for m in msgs:
        print(f"{m['role']:>9}: {m['content']}")
    return 0


def cmd_sessions_rm(args) -> int:
    ok = _get_sessions(args).delete(args.id)
    print("Session supprimée." if ok else f"Session {args.id} introuvable.")
    return 0 if ok else 1
