"""
Boucle de feedback qualité (Hermes Local).

Deux briques :
- **feedback utilisateur** : chaque réponse notée (+1/-1) avec commentaire,
  journalisée en JSONL. SEULS les hash SHA-256 de la requête et de la réponse sont
  stockés (pas de contenu en clair) : le feedback reste anonymisé et local.
- **évaluation périodique** : rejoue un jeu fixe de questions (ex.
  tests/fixtures/eval_rag.json) contre la KB, calcule précision@k / rappel@k au
  niveau document, et append le résultat à un historique JSONL
  (`qualite_history.jsonl`) — la qualité se lit dans le temps, sans LLM.

Action scheduler récurrente `evaluation_qualite` pour rejouer l'évaluation
automatiquement (via le daemon local).

Compatibilité : Python 3.12+
"""

import hashlib
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

DEFAULT_FEEDBACK_FILE = Config.BASE_DIR / "feedback.jsonl"
DEFAULT_HISTORIQUE_QUALITE = Config.BASE_DIR / "qualite_history.jsonl"


def _sha256(texte: str) -> str:
    return hashlib.sha256((texte or "").encode("utf-8")).hexdigest()


class FeedbackManager:
    """Feedback utilisateur (JSONL, hashé) + historique de qualité (JSONL)."""

    def __init__(self, db_path: Optional[Path] = None, historique_path: Optional[Path] = None):
        self.db_path = Path(db_path or DEFAULT_FEEDBACK_FILE)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.historique_path = Path(historique_path or DEFAULT_HISTORIQUE_QUALITE)

    def enregistrer(self, commande: str, requete: str, reponse: str, note: int,
                    commentaire: str = "") -> Dict[str, Any]:
        """Enregistre un feedback. note = +1 (utile) ou -1 (à revoir). Aucun contenu
        en clair : seuls les hash SHA-256 de la requête/réponse sont conservés."""
        if note not in (-1, 1):
            raise ValueError("note attendue : +1 ou -1")
        ligne = {
            "ts": datetime.now().isoformat(timespec="seconds"),
            "commande": commande,
            "note": note,
            "sha256_requete": _sha256(requete),
            "sha256_reponse": _sha256(reponse),
            "commentaire": commentaire,
        }
        with self.db_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(ligne, ensure_ascii=False) + "\n")
        return ligne

    def list(self, limite: int = 100) -> List[Dict[str, Any]]:
        if not self.db_path.exists():
            return []
        lignes = self.db_path.read_text(encoding="utf-8").splitlines()
        return [json.loads(l) for l in lignes[-limite:] if l.strip()]

    def stats(self) -> Dict[str, Any]:
        entrees = self.list(limite=10_000)
        par_note = {"+1": 0, "-1": 0}
        par_commande: Dict[str, int] = {}
        for e in entrees:
            cle = "+1" if e.get("note") == 1 else "-1"
            par_note[cle] += 1
            par_commande[e.get("commande", "?")] = par_commande.get(e.get("commande", "?"), 0) + 1
        total = len(entrees)
        return {
            "total": total,
            "positifs": par_note["+1"],
            "negatifs": par_note["-1"],
            "taux_positif": round(par_note["+1"] / total, 3) if total else None,
            "par_commande": par_commande,
            "dernier": entrees[-1]["ts"] if entrees else None,
        }

    def evaluer_jeu(self, jeu_path, kb=None, top_k: int = 5,
                    enregistrer_historique: bool = True) -> Dict[str, Any]:
        """Rejoue un jeu fixe de questions contre la KB et calcule P@k / R@k (niveau
        document : source retrouvée == source attendue). Résultat appendé à
        l'historique JSONL si demandé."""
        jeu = json.loads(Path(jeu_path).read_text(encoding="utf-8"))
        questions = jeu.get("questions", [])
        if kb is None:
            from hermes_local.knowledge.knowledge_base import KnowledgeBase
            kb = KnowledgeBase()
        par_question = []
        hits = 0
        for q in questions:
            attendue = q.get("source_attendue") or q.get("doc_id_attendu")
            try:
                res = kb.search(q["query"], top_k=top_k)
            except Exception as e:
                par_question.append({"id": q.get("id"), "erreur": str(e)})
                continue
            sources = [r.get("source", "") for r in res]
            ok = sum(1 for s in sources if s == attendue)
            hits += ok
            par_question.append({"id": q.get("id"), "attendue": attendue,
                                 "trouvee": ok, "top_sources": sources})
        n = len(questions)
        p_k = round(hits / (n * top_k), 3) if n else 0.0
        r_k = round(hits / n, 3) if n else 0.0
        res = {
            "ts": datetime.now().isoformat(timespec="seconds"),
            "jeu": str(jeu_path), "top_k": top_k, "questions": n,
            "precision@k": p_k, "rappel@k": r_k, "par_question": par_question,
        }
        if enregistrer_historique:
            with self.historique_path.open("a", encoding="utf-8") as f:
                f.write(json.dumps({k: v for k, v in res.items() if k != "par_question"},
                                   ensure_ascii=False) + "\n")
        return res

    def historique_qualite(self, limite: int = 50) -> List[Dict[str, Any]]:
        if not self.historique_path.exists():
            return []
        lignes = self.historique_path.read_text(encoding="utf-8").splitlines()
        return [json.loads(l) for l in lignes[-limite:] if l.strip()]
