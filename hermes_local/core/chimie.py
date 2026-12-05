"""
Vérifications chimiques déterministes (100 % local) pour le traitement des eaux.

Aucun modèle d'IA impliqué : stœchiométrie, masses molaires et structures
SMILES sont calculées par des bibliothèques scientifiques (ChemPy, RDKit).
Les imports sont paresseux : une bibliothèque optionnelle absente produit
une ChimieError explicite au lieu d'un ImportError.

Compatibilité : Python 3.12+
"""

import logging
import re
from typing import Any, Dict

logger = logging.getLogger(__name__)


class ChimieError(Exception):
    """Erreur de vérification chimique (formule invalide, bibliothèque absente...)."""


def _chempy():
    try:
        import chempy
        return chempy
    except ImportError as e:
        raise ChimieError("ChemPy non installé : uv pip install chempy") from e


def _rdkit_chem():
    try:
        from rdkit import Chem
        return Chem
    except ImportError as e:
        raise ChimieError("RDKit non installé : uv pip install rdkit") from e


def masse_molaire(formule: str) -> Dict[str, Any]:
    """Masse molaire (g/mol) d'une formule chimique (ex: 'H2SO4', 'FeCl3')."""
    chempy = _chempy()
    try:
        subs = chempy.Substance.from_formula(formule.strip())
    except Exception as e:
        raise ChimieError(f"Formule invalide : {formule!r} ({e})") from e
    return {
        "formule": str(subs),
        "nom": subs.name,
        "masse_molaire_g_mol": round(subs.mass, 6),
    }


def _parse_equation(equation: str):
    sep = "->" if "->" in equation else ("→" if "→" in equation else None)
    if sep is None:
        raise ChimieError("Équation attendue sous la forme 'A + B -> C'")
    gauche, droite = equation.split(sep, 1)
    sans_coeff = lambda t: re.sub(r"^\d+\s*", "", t.strip())
    reactifs = [sans_coeff(r) for r in gauche.split("+") if sans_coeff(r)]
    produits = [sans_coeff(p) for p in droite.split("+") if sans_coeff(p)]
    if not reactifs or not produits:
        raise ChimieError(f"Équation incomplète : {equation!r}")
    return reactifs, produits


def equilibrer(equation: str) -> Dict[str, Any]:
    """Équilibre une équation chimique 'reactifs -> produits'."""
    chempy = _chempy()
    reactifs, produits = _parse_equation(equation)
    try:
        coeff_r, coeff_p = chempy.balance_stoichiometry(set(reactifs), set(produits))
    except Exception as e:
        raise ChimieError(f"Équation non équilibrrable : {equation!r} ({e})") from e
    coeff_r = {str(k): int(v) for k, v in coeff_r.items()}
    coeff_p = {str(k): int(v) for k, v in coeff_p.items()}
    eq = " + ".join(f"{v} {k}" for k, v in sorted(coeff_r.items()))
    eq += " -> " + " + ".join(f"{v} {k}" for k, v in sorted(coeff_p.items()))
    return {
        "equation": equation.strip(),
        "equilibree": eq,
        "reactifs": coeff_r,
        "produits": coeff_p,
    }


def reactif_limitant(equation: str, quantites: Dict[str, float], unite: str = "mol") -> Dict[str, Any]:
    """
    Détermine le réactif limitant et l'avancement maximal.
    quantites : {formule: quantité} (mol par défaut, ou grammes si unite='g').
    """
    chempy = _chempy()
    if unite not in ("mol", "g"):
        raise ChimieError("unite doit être 'mol' ou 'g'")
    coeff = equilibrer(equation)["reactifs"]
    dispo: Dict[str, float] = {}
    for formule, qte in quantites.items():
        if formule not in coeff:
            raise ChimieError(f"{formule!r} n'est pas un réactif de l'équation")
        if unite == "g":
            qte = qte / masse_molaire(formule)["masse_molaire_g_mol"]
        dispo[formule] = qte
    if not dispo:
        raise ChimieError("aucune quantité fournie")
    limitant = min(dispo, key=lambda f: dispo[f] / coeff[f])
    avancement = dispo[limitant] / coeff[limitant]
    return {
        "reactif_limitant": limitant,
        "avancement_max_mol": round(avancement, 9),
        "restes_mol": {f: round(dispo[f] - avancement * coeff[f], 9) for f in dispo},
    }


def smiles_info(smiles: str) -> Dict[str, Any]:
    """Valide un SMILES et renvoie formule, masse molaire et structure (RDKit)."""
    Chem = _rdkit_chem()
    from rdkit.Chem import Descriptors, rdMolDescriptors
    mol = Chem.MolFromSmiles(smiles.strip())
    if mol is None:
        raise ChimieError(f"SMILES invalide : {smiles!r}")
    return {
        "smiles": smiles.strip(),
        "smiles_canonique": Chem.MolToSmiles(mol),
        "formule": rdMolDescriptors.CalcMolFormula(mol),
        "masse_molaire_g_mol": round(Descriptors.MolWt(mol), 6),
        "nb_atomes": mol.GetNumAtoms(),
        "nb_liaisons": mol.GetNumBonds(),
    }
