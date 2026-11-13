"""
Finances personnelles (espace privé) de Hermes Local.

Transactions en JSON local (Config.FINANCES_FILE) :
    - montant > 0 = recette, < 0 = dépense
    - catégories, compte, tags, filtres par mois/catégorie
    - budget mensuel et solde restant
    - import CSV (séparateur ';' ou ',') : date;montant;categorie;description

Compatibilité : Python 3.12+
"""

import csv
import json
import logging
import uuid
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

DEFAULT_FILE = Config.FINANCES_FILE


@dataclass
class Transaction:
    date: str           # AAAA-MM-JJ
    montant: float
    categorie: str = "autre"
    description: str = ""
    compte: str = "courant"
    tags: List[str] = field(default_factory=list)
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    created_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id, "date": self.date, "montant": self.montant,
            "categorie": self.categorie, "description": self.description,
            "compte": self.compte, "tags": self.tags, "created_at": self.created_at
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Transaction":
        return cls(
            id=data["id"], date=data["date"], montant=float(data["montant"]),
            categorie=data.get("categorie", "autre"), description=data.get("description", ""),
            compte=data.get("compte", "courant"), tags=list(data.get("tags", [])),
            created_at=data.get("created_at", datetime.now().isoformat(timespec="seconds"))
        )


class Finances:
    """Gestionnaire de transactions personnelles en JSON local."""

    def __init__(self, db_path: Optional[Path] = None):
        self.db_path = Path(db_path or DEFAULT_FILE)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.transactions: List[Transaction] = []
        self.budgets: Dict[str, float] = {}
        self._load()

    def _load(self) -> None:
        if self.db_path.exists():
            try:
                data = json.loads(self.db_path.read_text(encoding="utf-8"))
                self.transactions = [Transaction.from_dict(t) for t in data.get("transactions", [])]
                self.budgets = {k: float(v) for k, v in data.get("budgets", {}).items()}
            except (json.JSONDecodeError, KeyError) as e:
                logger.error("Finances illisibles (%s), démarrage à vide", e)
                self.transactions, self.budgets = [], {}

    def _save(self) -> None:
        self.db_path.write_text(
            json.dumps({
                "transactions": [t.to_dict() for t in self.transactions],
                "budgets": self.budgets
            }, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

    def add(self, date_str: Optional[str] = None, montant: float = 0.0,
            categorie: str = "autre", description: str = "",
            compte: str = "courant", tags: Optional[List[str]] = None) -> Transaction:
        if date_str is None:
            date_str = date.today().isoformat()
        t = Transaction(date=date_str, montant=float(montant), categorie=categorie,
                        description=description, compte=compte, tags=tags or [])
        self.transactions.append(t)
        self._save()
        return t

    def list(self, mois: Optional[str] = None, categorie: Optional[str] = None,
             compte: Optional[str] = None) -> List[Transaction]:
        res = self.transactions
        if mois:
            res = [t for t in res if t.date.startswith(mois)]
        if categorie:
            res = [t for t in res if t.categorie == categorie]
        if compte:
            res = [t for t in res if t.compte == compte]
        return sorted(res, key=lambda t: t.date, reverse=True)

    def delete(self, transaction_id: str) -> bool:
        for t in self.transactions:
            if t.id == transaction_id or t.id.startswith(transaction_id):
                self.transactions.remove(t)
                self._save()
                return True
        return False

    def import_csv(self, path, compte: str = "courant") -> int:
        """Importe un CSV : date;montant;categorie;description (séparateur auto)."""
        path = Path(path)
        if not path.exists():
            raise FileNotFoundError(f"Fichier introuvable : {path}")
        texte = path.read_text(encoding="utf-8-sig")
        sample = texte[:2048]
        try:
            dialect = csv.Sniffer().sniff(sample, delimiters=";,\t")
        except csv.Error:
            dialect = csv.excel
        n = 0
        for row in csv.reader(texte.splitlines(), dialect):
            if not row or len(row) < 2:
                continue
            if row[0].strip().lower() in ("date", ""):
                continue
            try:
                montant = float(row[1].replace(",", ".").strip())
            except ValueError:
                continue
            self.add(date_str=row[0].strip(), montant=montant,
                     categorie=row[2].strip() if len(row) > 2 and row[2].strip() else "autre",
                     description=row[3].strip() if len(row) > 3 else "",
                     compte=compte)
            n += 1
        return n

    def set_budget(self, mois: str, montant: float) -> None:
        self.budgets[mois] = float(montant)
        self._save()

    def stats_mois(self, mois: Optional[str] = None) -> Dict[str, Any]:
        """Stats d'un mois 'AAAA-MM' (mois courant par défaut)."""
        mois = mois or date.today().strftime("%Y-%m")
        trs = self.list(mois=mois)
        depenses = sum(-t.montant for t in trs if t.montant < 0)
        recettes = sum(t.montant for t in trs if t.montant > 0)
        par_categorie: Dict[str, float] = {}
        for t in trs:
            if t.montant < 0:
                par_categorie[t.categorie] = round(par_categorie.get(t.categorie, 0.0) - t.montant, 2)
        budget = self.budgets.get(mois)
        return {
            "mois": mois,
            "nb_transactions": len(trs),
            "depenses": round(depenses, 2),
            "recettes": round(recettes, 2),
            "solde": round(recettes - depenses, 2),
            "par_categorie": dict(sorted(par_categorie.items(), key=lambda kv: -kv[1])),
            "budget": budget,
            "reste": round(budget - depenses, 2) if budget is not None else None
        }

    def stats(self) -> Dict[str, Any]:
        return {
            "total_transactions": len(self.transactions),
            "mois_courant": self.stats_mois(),
            "budgets": dict(self.budgets),
            "db_path": str(self.db_path)
        }
