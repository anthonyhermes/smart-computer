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


def nanofiltration(debit_kg_s: float = 1.0, salinite_g_l: float = 10.0,
                   pression_feed_bar: float = 10.0, recovery: float = 0.5,
                   aire_m2: float = 500.0, rejet_nacl: float = 0.5,
                   perte_charge_bar: float = 1.0) -> Dict[str, Any]:
    """
    Modèle NF 0D (pack ionique MCAS Na+/Cl-) : rejet par soluté, renvoie
    débits/concentrations perméat et rétentat. Solveur NLP (IPOPT) requis.
    """
    if debit_kg_s <= 0 or salinite_g_l < 0 or pression_feed_bar <= 0:
        raise EauxError("débit et pression > 0, salinité >= 0")
    if not 0.0 < recovery < 1.0:
        raise EauxError("recovery (taux de récupération) entre 0 et 1 exclus")
    if not 0.0 <= rejet_nacl < 1.0:
        raise EauxError("rejet_nacl dans [0, 1[")
    try:
        from pyomo.environ import ConcreteModel, value
        from idaes.core import FlowsheetBlock
        from idaes.core.util.model_statistics import degrees_of_freedom
        from watertap.property_models.multicomp_aq_sol_prop_pack import MCASParameterBlock
        from watertap.unit_models import Nanofiltration0D
        from watertap.core.solvers import get_solver
    except ImportError as e:
        raise EauxError("WaterTAP/Pyomo non installé : uv pip install watertap pyomo") from e

    m = ConcreteModel()
    m.fs = FlowsheetBlock(dynamic=False)
    m.fs.properties = MCASParameterBlock(
        solute_list=["Na_+", "Cl_-"],
        diffusivity_data={("Liq", "Na_+"): 1.33e-09, ("Liq", "Cl_-"): 2.03e-09},
        mw_data={"H2O": 0.018, "Na_+": 0.023, "Cl_-": 0.035},
        stokes_radius_data={"Na_+": 1.84e-10, "Cl_-": 1.21e-10},
        charge={"Na_+": 1, "Cl_-": -1},
    )
    m.fs.unit = Nanofiltration0D(property_package=m.fs.properties, has_pressure_change=True)
    u = m.fs.unit
    mol_h2o = debit_kg_s * (1 - salinite_g_l / 1000.0) / 0.018
    mol_nacl = debit_kg_s * (salinite_g_l / 1000.0) / 0.058
    u.inlet.flow_mol_phase_comp[0, "Liq", "H2O"].fix(mol_h2o)
    u.inlet.flow_mol_phase_comp[0, "Liq", "Na_+"].fix(mol_nacl)
    u.inlet.flow_mol_phase_comp[0, "Liq", "Cl_-"].fix(mol_nacl)
    u.inlet.temperature[0].fix(298.15)
    u.inlet.pressure[0].fix(pression_feed_bar * 1e5)
    u.recovery_solvent.fix(recovery)
    u.rejection_comp.fix(rejet_nacl)
    u.permeate.pressure[0].fix(1e5)
    u.deltaP.fix(-perte_charge_bar * 1e5)
    u.area.fix(aire_m2)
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

    perm_h2o = value(u.permeate.flow_mol_phase_comp[0, "Liq", "H2O"])
    perm_nacl = value(u.permeate.flow_mol_phase_comp[0, "Liq", "Na_+"]) * 0.058
    ret_nacl = (mol_nacl * 0.058) - perm_nacl
    return {
        "modele": "Nanofiltration0D (WaterTAP, MCAS Na+/Cl-)",
        "alimentation_kg_s": debit_kg_s,
        "salinite_alim_g_l": salinite_g_l,
        "recovery_solvant": recovery,
        "rejet_nacl": rejet_nacl,
        "permeat_kg_s": round(perm_h2o * 0.018 + perm_nacl, 6),
        "permeat_nacl_g_l": round(perm_nacl / (perm_h2o * 0.018) * 1000.0, 4) if perm_h2o > 0 else None,
        "retentat_nacl_g_l": round(ret_nacl / ((mol_h2o - perm_h2o) * 0.018) * 1000.0, 4),
        "solveur": terme,
    }


_CONC_ADM1 = {  # concentrations d'alimentation par défaut (kg/m3), profil test WaterTAP
    "S_su": 0.01, "S_aa": 0.001, "S_fa": 0.001, "S_va": 0.001, "S_bu": 0.001,
    "S_pro": 0.001, "S_ac": 0.001, "S_h2": 1e-8, "S_ch4": 1e-5, "S_IC": 0.48,
    "S_IN": 0.14, "S_I": 0.02, "X_c": 2.0, "X_ch": 5.0, "X_pr": 20.0, "X_li": 5.0,
    "X_su": 0.0, "X_aa": 0.010, "X_fa": 0.010, "X_c4": 0.010, "X_pro": 0.010,
    "X_ac": 0.010, "X_h2": 0.010, "X_I": 25.0,
}


def digestion_anaerobie(debit_m3_j: float = 170.0, volume_liquide_m3: float = 3400.0,
                        volume_gaz_m3: float = 300.0, temperature_c: float = 35.0) -> Dict[str, Any]:
    """
    Digesteur anaérobie ADM1 (WaterTAP) : produit le débit de biogaz (CH4)
    et la DCO soluble en sortie. Solveur NLP (IPOPT) requis.
    """
    if debit_m3_j <= 0 or volume_liquide_m3 <= 0 or volume_gaz_m3 <= 0:
        raise EauxError("débit et volumes doivent être > 0")
    try:
        from pyomo.environ import ConcreteModel, value
        from idaes.core import FlowsheetBlock
        from idaes.core.util.model_statistics import degrees_of_freedom
        import idaes.core.util.scaling as iscale
        from watertap.property_models.unit_specific.anaerobic_digestion.adm1_properties import (
            ADM1ParameterBlock)
        from watertap.property_models.unit_specific.anaerobic_digestion.adm1_properties_vapor import (
            ADM1_vaporParameterBlock)
        from watertap.property_models.unit_specific.anaerobic_digestion.adm1_reactions import (
            ADM1ReactionParameterBlock)
        from watertap.unit_models.anaerobic_digester import AD
        from watertap.core.solvers import get_solver
    except ImportError as e:
        raise EauxError("WaterTAP/Pyomo non installé : uv pip install watertap pyomo") from e

    m = ConcreteModel()
    m.fs = FlowsheetBlock(dynamic=False)
    m.fs.props = ADM1ParameterBlock()
    m.fs.props_vap = ADM1_vaporParameterBlock()
    m.fs.rxn_props = ADM1ReactionParameterBlock(property_package=m.fs.props)
    m.fs.unit = AD(
        liquid_property_package=m.fs.props,
        vapor_property_package=m.fs.props_vap,
        reaction_package=m.fs.rxn_props,
        has_heat_transfer=True,
        has_pressure_change=False,
    )
    u = m.fs.unit
    temp_k = 273.15 + temperature_c
    u.inlet.flow_vol.fix(debit_m3_j / 24 / 3600)
    u.inlet.temperature.fix(temp_k)
    u.inlet.pressure.fix(101325)
    for comp, c in _CONC_ADM1.items():
        u.inlet.conc_mass_comp[0, comp].fix(c)
    u.inlet.cations[0].fix(0.04)
    u.inlet.anions[0].fix(0.02)
    u.volume_liquid.fix(volume_liquide_m3)
    u.volume_vapor.fix(volume_gaz_m3)
    u.liquid_outlet.temperature.fix(temp_k)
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

    ch4_kg_s = value(u.vapor_outlet.flow_mass_comp[0, "S_ch4"])
    dco_soluble = sum(value(u.liquid_outlet.conc_mass_comp[0, c])
                      for c in ("S_su", "S_aa", "S_fa", "S_va", "S_bu", "S_pro", "S_ac"))
    return {
        "modele": "AnaerobicDigester ADM1 (WaterTAP)",
        "debit_m3_j": debit_m3_j,
        "volume_liquide_m3": volume_liquide_m3,
        "biogaz_ch4_kg_s": round(ch4_kg_s, 9),
        "biogaz_ch4_m3_j": round(ch4_kg_s / 0.717 * 86400, 3),
        "dco_soluble_sortie_kg_m3": round(dco_soluble, 6),
        "solveur": terme,
    }
