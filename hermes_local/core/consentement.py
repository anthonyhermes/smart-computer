"""Consentement éclairé et estimation des coûts pour le fallback API Mistral (lot 8c — finition C2).

Règles :
- aucun appel payant vers l'API externe sans consentement explicite (REFUS par défaut) ;
- opt-in non interactif : variable d'environnement HERMES_API_CONSENTEMENT_DONNE=1 ;
- chaque décision (accord ou refus) est journalisée dans Config.LOGS_DIR/api_calls.jsonl
  avec les champs (action, cout, autorise, ts, profil) — jamais de contenu de prompt ;
- chaque appel autorisé est journalisé avec son coût réel (champ `usage` de la réponse,
  sinon coût estimé) dans Config.API_CALLS_LOG, qui alimente le compteur existant
  api_externe_jour (hash SHA-256 du prompt, jamais le contenu).

Compatibilité : Python 3.12+
"""

import hashlib
import json
import logging
import math
import os
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Union

logger = logging.getLogger(__name__)

# Tarif indicatif de l'API Mistral, en €/1k tokens (prix publics 2025, ordre de
# grandeur — pour l'estimation avant consentement, pas une facture).
TABLE_PRIX: Dict[str, Dict[str, float]] = {
    "mistral-tiny": {"entree": 0.00023, "sortie": 0.00023},
    "mistral-small": {"entree": 0.00092, "sortie": 0.00276},
    "mistral-medium": {"entree": 0.00230, "sortie": 0.00920},
    "mistral-large-latest": {"entree": 0.00184, "sortie": 0.00552},
    "mistral-large-2411": {"entree": 0.00184, "sortie": 0.00552},
    "pixtral-12b-2409": {"entree": 0.00014, "sortie": 0.00014},
    "codestral-latest": {"entree": 0.00028, "sortie": 0.00083},
    "ministral-3b-latest": {"entree": 0.00009, "sortie": 0.00009},
    "ministral-8b-latest": {"entree": 0.00018, "sortie": 0.00018},
}
# Modèle inconnu : on prend le tarif "large" (conservateur) plutôt que 0.
PRIX_DEFAUT: Dict[str, float] = {"entree": 0.00184, "sortie": 0.00552}

# Heuristique d'estimation de tokens : ~4 caractères par token + overhead par message.
CARS_PAR_TOKEN = 4
OVERHEAD_TOKENS_PAR_MESSAGE = 4

# Variable d'environnement d'opt-in non interactif.
ENV_CONSENTEMENT = "HERMES_API_CONSENTEMENT_DONNE"
_REPONSES_OUI = {"o", "oui", "y", "yes", "1"}


def prix_modele(model: str) -> Dict[str, float]:
    """Tarif €/1k tokens (entree/sortie) d'un modèle ; défaut conservateur si inconnu."""
    if not model:
        return dict(PRIX_DEFAUT)
    if model in TABLE_PRIX:
        return dict(TABLE_PRIX[model])
    # Variantes ("mistral-large-2507", ...) rattachées au préfixe connu.
    for nom, prix in TABLE_PRIX.items():
        if model.startswith(nom) or nom.startswith(model):
            return dict(prix)
    return dict(PRIX_DEFAUT)


def estimer_tokens_entree(messages: Optional[Sequence[Any]]) -> int:
    """Estimation des tokens d'entrée d'une liste de messages (heuristique 4 cars/token)."""
    total = 0
    for m in messages or []:
        contenu = str(m.get("content", "")) if isinstance(m, dict) else str(m)
        total += OVERHEAD_TOKENS_PAR_MESSAGE + max(1, math.ceil(len(contenu) / CARS_PAR_TOKEN))
    return total


def estimer_cout(messages: Optional[Sequence[Any]], model: str = "mistral-tiny",
                 max_tokens: int = 2048) -> Dict[str, Any]:
    """Estime le coût d'un appel chat AVANT envoi (borne haute).

    tokens_estimes = entrée estimée + sortie supposée (min(max_tokens, entrée)).
    cout_eur = entree/1000 * prix_entree + sortie/1000 * prix_sortie.

    Returns:
        Dict avec tokens_entree, tokens_sortie, tokens_estimes, cout_eur, model.
    """
    entree = estimer_tokens_entree(messages)
    sortie = min(max(1, int(max_tokens or 2048)), max(1, entree))
    prix = prix_modele(model)
    cout = entree / 1000 * prix["entree"] + sortie / 1000 * prix["sortie"]
    return {
        "model": model,
        "tokens_entree": entree,
        "tokens_sortie": sortie,
        "tokens_estimes": entree + sortie,
        "cout_eur": round(cout, 6),
    }


def cout_depuis_usage(usage: Any, model: str) -> Optional[float]:
    """Coût réel (€) à partir du champ `usage` de la réponse API ; None si absent/incomplet."""
    if not isinstance(usage, dict):
        return None
    prompt_tokens = usage.get("prompt_tokens")
    completion_tokens = usage.get("completion_tokens")
    if prompt_tokens is None or completion_tokens is None:
        return None
    prix = prix_modele(model)
    return round(prompt_tokens / 1000 * prix["entree"] + completion_tokens / 1000 * prix["sortie"], 6)


def consentement_donne_env() -> bool:
    """Opt-in non interactif : HERMES_API_CONSENTEMENT_DONNE=1 (vrai si 1/true/yes/oui/on)."""
    return os.environ.get(ENV_CONSENTEMENT, "").strip().lower() in ("1", "true", "yes", "oui", "on")


def _config():
    """Import tardif pour éviter tout cycle d'import (Config ne dépend pas de ce module)."""
    from hermes_local.core.config import Config
    return Config


def _profil_actif() -> Optional[str]:
    """Nom du profil actif (HERMES_PROFIL > profils/actif.json), None sinon. Jamais d'exception."""
    try:
        return _config().profil_actif()
    except Exception:
        return None


def chemin_journal_consentement() -> Path:
    """Journal des décisions de consentement : Config.LOGS_DIR/api_calls.jsonl."""
    return _config().LOGS_DIR / "api_calls.jsonl"


def _ecrire_jsonl(path: Path, entry: Dict[str, Any]) -> None:
    """Ajoute une ligne JSON à `path` (création du parent incluse). Best-effort."""
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    except OSError as e:
        logger.warning("Journal %s illisible : %s", path, e)


def _normaliser_cout(cout: Any) -> Any:
    """Normalise le paramètre `cout` pour le journal : dict -> {cout_eur, tokens_estimes}, sinon tel quel."""
    if isinstance(cout, dict):
        return {
            "cout_eur": cout.get("cout_eur"),
            "tokens_estimes": cout.get("tokens_estimes"),
        }
    return cout


def _format_cout(cout: Any) -> str:
    if isinstance(cout, dict):
        eur = cout.get("cout_eur")
        tok = cout.get("tokens_estimes")
        return f"{eur:.6f} € (~{tok} tokens)" if isinstance(eur, (int, float)) else str(cout)
    if isinstance(cout, (int, float)):
        return f"{cout:.6f} €"
    return str(cout)


def demander_consentement(action: str, cout: Any, details: str = "", args: Any = None) -> bool:
    """Demande le consentement avant une action payante. REFUS par défaut.

    Args:
        action: nom de l'action (ex. "chat_api_mistral").
        cout: coût estimé — dict renvoyé par estimer_cout(), ou float en €.
        details: description courte affichée dans le prompt (jamais journalisée).
        args: injection pour tests/scripts — None (input interactif), un callable
            fn(prompt) -> str, une liste de réponses consommées dans l'ordre,
            ou un dict {"input_fn": callable, "reponses": [str, ...]}.

    Returns:
        True si consentement explicite (ou HERMES_API_CONSENTEMENT_DONNE=1), False sinon.

    Chaque décision est journalisée dans Config.LOGS_DIR/api_calls.jsonl :
    {ts, action, cout, autorise, profil} — jamais de contenu de prompt.
    """
    autorise = False
    if consentement_donne_env():
        autorise = True
    else:
        reponses: Optional[List[str]] = None
        input_fn: Optional[Callable[[str], str]] = None
        if callable(args):
            input_fn = args
        elif isinstance(args, dict):
            input_fn = args.get("input_fn")
            reponses = list(args.get("reponses") or [])
        elif isinstance(args, (list, tuple)):
            reponses = list(args)
        if input_fn is None:
            input_fn = input  # résolu à l'appel : monkeypatchable dans les tests
        prompt = (
            f"[hermes] {action} — coût estimé : {_format_cout(cout)}\n"
            f"  {details}\n"
            f"  Autoriser cet appel payant vers l'API externe ? [o/N] : "
        )
        try:
            if reponses is not None:
                rep = reponses.pop(0) if reponses else ""
            else:
                rep = input_fn(prompt)
            autorise = str(rep).strip().lower() in _REPONSES_OUI
        except (EOFError, KeyboardInterrupt):
            autorise = False  # jamais de consentement implicite
    entry = {
        "ts": time.time(),
        "action": action,
        "cout": _normaliser_cout(cout),
        "autorise": autorise,
        "profil": _profil_actif(),
    }
    _ecrire_jsonl(chemin_journal_consentement(), entry)
    return autorise


def journaliser_appel_api(endpoint: str, model: str, prompt_text: str,
                          cout_eur: Optional[float] = None,
                          tokens_entree: Optional[int] = None,
                          tokens_sortie: Optional[int] = None,
                          commande: str = "") -> None:
    """Journalise un appel API externe autorisé dans Config.API_CALLS_LOG (JSONL).

    C'est le fichier qu'alimente le compteur journalier existant api_externe_jour :
    l'entrée porte désormais aussi le coût (cout_eur) et les tokens réels quand ils
    sont connus. Jamais de contenu : hash SHA-256 du prompt + taille uniquement.
    """
    from hermes_local.core.config import Config
    entry: Dict[str, Any] = {
        "ts": time.time(),
        "endpoint": endpoint,
        "model": model,
        "prompt_sha256": hashlib.sha256((prompt_text or "").encode("utf-8")).hexdigest(),
        "chars": len(prompt_text or ""),
        "commande": commande,
    }
    if cout_eur is not None:
        entry["cout_eur"] = cout_eur
    if tokens_entree is not None:
        entry["tokens_entree"] = tokens_entree
    if tokens_sortie is not None:
        entry["tokens_sortie"] = tokens_sortie
    _ecrire_jsonl(Config.API_CALLS_LOG, entry)


def cout_api_stats(jours: int = 1) -> Dict[str, Any]:
    """Compteur journalier AVEC coût : lit Config.API_CALLS_LOG (comme api_calls_stats)
    et cumule les cout_eur présents.

    Returns:
        {"total": nb_appels, "cout_eur_total": float, "fenetre_jours": jours,
         "par_endpoint": {endpoint: nb}}
    """
    from hermes_local.core.config import Config
    path = Config.API_CALLS_LOG
    if not path.exists():
        return {"total": 0, "cout_eur_total": 0.0, "fenetre_jours": jours, "par_endpoint": {}}
    seuil = time.time() - jours * 86400
    total = 0
    cout_total = 0.0
    par_endpoint: Dict[str, int] = {}
    try:
        with open(path, encoding="utf-8") as f:
            for ligne in f:
                ligne = ligne.strip()
                if not ligne:
                    continue
                try:
                    e = json.loads(ligne)
                except ValueError:
                    continue
                if e.get("ts", 0) >= seuil:
                    total += 1
                    endpoint = e.get("endpoint", "?")
                    par_endpoint[endpoint] = par_endpoint.get(endpoint, 0) + 1
                    if isinstance(e.get("cout_eur"), (int, float)):
                        cout_total += e["cout_eur"]
    except OSError:
        pass
    return {
        "total": total,
        "cout_eur_total": round(cout_total, 6),
        "fenetre_jours": jours,
        "par_endpoint": par_endpoint,
    }


def decisions_consentement(limite: int = 100) -> List[Dict[str, Any]]:
    """Relit les dernières décisions de consentement journalisées (audit UI/tests)."""
    path = chemin_journal_consentement()
    if not path.exists():
        return []
    lignes = [l for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    out: List[Dict[str, Any]] = []
    for ligne in lignes[-max(1, limite):]:
        try:
            out.append(json.loads(ligne))
        except ValueError:
            continue
    return out
