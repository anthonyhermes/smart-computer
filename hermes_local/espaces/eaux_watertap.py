"""
Modélisation membranaire par WaterTAP (osmose inverse 0D, 100 % local).

Construit un modèle ReverseOsmosis0D (Pyomo/IDAES) entièrement spécifié et le
résout avec le solveur WaterTAP (IPOPT requis sur la machine). Imports
paresseux : sans WaterTAP ni solveur NLP, une EauxError explicite est levée.

Compatibilité : Python 3.12+
"""

import logging
from typing import Any, Dict

from hermes_local.espaces.eaux import EauxError

logger = logging.getLogger(__name__)


def osmose_inverse(debit_kg_s: float = 1.0, salinite_g_l: float = 35.0,
                   pression_feed_bar: float = 50.0, aire_m2: float = 50.0,
                   a_comp: float = 4.2e-12, b_comp: float = 3.5e-8,
                   perte_charge_bar: float = 3.0, cp_modulus: float = 1.1) -> Dict[str, Any]:
    """
    Modèle RO 0D : alimentation eau salée (NaCl), renvoie débits/concentrations
    perméat et rétentat, taux de récupération massique et état du solveur.
    """
    if debit_kg_s <= 0 or salinite_g_l < 0 or pression_feed_bar <= 0 or aire_m2 <= 0:
        raise EauxError("débit, pression et aire doivent être > 0, salinité >= 0")
    try:
        from pyomo.environ import ConcreteModel, value
        from idaes.core import FlowsheetBlock
        from idaes.core.util.model_statistics import degrees_of_freedom
        import watertap.property_models.NaCl_prop_pack as props
        from watertap.unit_models.reverse_osmosis_0D import (
            ReverseOsmosis0D, ConcentrationPolarizationType, MassTransferCoefficient)
        from watertap.core.solvers import get_solver
    except ImportError as e:
        raise EauxError("WaterTAP/Pyomo non installé : uv pip install watertap pyomo") from e

    frac_nacl = salinite_g_l / 1000.0
    m = ConcreteModel()
    m.fs = FlowsheetBlock(dynamic=False)
    m.fs.properties = props.NaClParameterBlock()
    m.fs.unit = ReverseOsmosis0D(
        property_package=m.fs.properties,
        has_pressure_change=True,
        concentration_polarization_type=ConcentrationPolarizationType.fixed,
        mass_transfer_coefficient=MassTransferCoefficient.none,
    )
    u = m.fs.unit
    u.inlet.flow_mass_phase_comp[0, "Liq", "NaCl"].fix(debit_kg_s * frac_nacl)
    u.inlet.flow_mass_phase_comp[0, "Liq", "H2O"].fix(debit_kg_s * (1 - frac_nacl))
    u.inlet.pressure[0].fix(pression_feed_bar * 1e5)
    u.inlet.temperature[0].fix(298.15)
    u.deltaP.fix(-perte_charge_bar * 1e5)
    u.area.fix(aire_m2)
    u.A_comp.fix(a_comp)
    u.B_comp.fix(b_comp)
    u.permeate.pressure[0].fix(101325.0)
    u.feed_side.cp_modulus.fix(cp_modulus)
    dof = degrees_of_freedom(m)
    if dof != 0:
        raise EauxError(f"modèle non entièrement spécifié (DDL={dof})")

    try:
        solver = get_solver()
        res = solver.solve(m, tee=False)
        terme = str(res.solver.termination_condition)
    except Exception as e:
        raise EauxError(
            "résolution impossible : un solveur NLP (IPOPT) est requis "
            f"(watertap.core.solvers.get_solver) — détail : {e}") from e

    perm_h2o = value(u.mixed_permeate[0].flow_mass_phase_comp["Liq", "H2O"])
    perm_nacl = value(u.mixed_permeate[0].flow_mass_phase_comp["Liq", "NaCl"])
    perm_total = perm_h2o + perm_nacl
    return {
        "modele": "ReverseOsmosis0D (WaterTAP)",
        "alimentation_kg_s": debit_kg_s,
        "salinite_alim_g_l": salinite_g_l,
        "pression_feed_bar": pression_feed_bar,
        "aire_m2": aire_m2,
        "recuperation_massique": round(value(u.recovery_mass_phase_frac[0, "Liq"]), 6),
        "permeat_kg_s": round(perm_total, 6),
        "permeat_nacl_g_l": round(perm_nacl / perm_total * 1000.0, 4) if perm_total > 0 else None,
        "retentat_kg_s": round(debit_kg_s - perm_total, 6),
        "retentat_nacl_g_l": round((debit_kg_s * frac_nacl - perm_nacl) / max(debit_kg_s - perm_total, 1e-12) * 1000.0, 4),
        "solveur": terme,
    }
