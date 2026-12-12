"""Définition de base de la classe Skill (module feuille, sans dépendance vers skills.py).

Séparé de `hermes_local.espaces.skills` pour éviter tout cycle d'import :
les modules `<domaine>_skills.py` n'importent que cette feuille, et `skills.py`
ré-exporte `Skill` (les imports existants `from ...skills import Skill`
continuent de fonctionner).

Compatibilité : Python 3.12+
"""

from dataclasses import dataclass, field
from typing import Any, Callable, Dict, Optional


@dataclass
class Skill:
    nom: str
    description: str
    params: Dict[str, str] = field(default_factory=dict)  # nom -> type ("str", "int", ...)
    write: bool = False
    handler: Optional[Callable[..., Any]] = None
    confiance: int = 0  # 0 = pas de fiche_calcul ; 1-4 = niveau (voir core.fiche)
    confiance_fn: Optional[Callable[[Dict[str, Any]], int]] = None  # confiance dynamique selon params
    alias: Dict[str, str] = field(default_factory=dict)  # ancien nom -> nouveau nom (déprécié)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "nom": self.nom,
            "description": self.description,
            "params": self.params,
            "write": self.write,
            "confiance": self.confiance,
        }
