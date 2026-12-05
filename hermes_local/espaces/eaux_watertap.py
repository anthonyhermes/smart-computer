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


_CONC_ASM1 = {  # alimentation type bassin d'aération (g/m3), profil test WaterTAP
    "S_I": 27.0, "S_S": 58.0, "X_I": 92.0, "X_S": 363.0, "X_BH": 50.0,
    "X_BA": 0.0, "X_P": 0.0, "S_O": 0.0, "S_NO": 0.0, "S_NH": 23.0,
    "S_ND": 5.0, "X_ND": 16.0,
}


def bassin_aeration(debit_m3_j: float = 20648.0, volume_m3: float = 500.0,
                    o2_injecte_g_m3s: float = 2e-3, temperature_c: float = 35.0) -> Dict[str, Any]:
    """
    Bassin d'aération ASM1 (WaterTAP) : cinétique boue activée, renvoie
    DCO soluble, NH4, O2 et biomasse en sortie. Solveur NLP (IPOPT) requis.
    """
    if debit_m3_j <= 0 or volume_m3 <= 0:
        raise EauxError("débit et volume doivent être > 0")
    try:
        from pyomo.environ import ConcreteModel, value, units
        from idaes.core import FlowsheetBlock
        from idaes.core.util.model_statistics import degrees_of_freedom
        from watertap.property_models.unit_specific.activated_sludge.asm1_properties import (
            ASM1ParameterBlock)
        from watertap.property_models.unit_specific.activated_sludge.asm1_reactions import (
            ASM1ReactionParameterBlock)
        from watertap.unit_models import AerationTank
        from watertap.core.solvers import get_solver
    except ImportError as e:
        raise EauxError("WaterTAP/Pyomo non installé : uv pip install watertap pyomo") from e

    m = ConcreteModel()
    m.fs = FlowsheetBlock(dynamic=False)
    m.fs.properties = ASM1ParameterBlock()
    m.fs.reactions = ASM1ReactionParameterBlock(property_package=m.fs.properties)
    m.fs.unit = AerationTank(property_package=m.fs.properties, reaction_package=m.fs.reactions)
    u = m.fs.unit
    u.inlet.flow_vol.fix(debit_m3_j * units.m**3 / units.day)
    u.inlet.temperature.fix((273.15 + temperature_c) * units.K)
    u.inlet.pressure.fix(1 * units.atm)
    for comp, c in _CONC_ASM1.items():
        u.inlet.conc_mass_comp[0, comp].fix(c * units.g / units.m**3)
    u.inlet.alkalinity.fix(7 * units.mol / units.m**3)
    u.volume.fix(volume_m3)
    u.injection.fix(0)
    u.injection[0, "Liq", "S_O"].fix(o2_injecte_g_m3s / 1000.0)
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

    g_m3 = lambda c: round(value(u.outlet.conc_mass_comp[0, c]), 4)
    return {
        "modele": "AerationTank ASM1 (WaterTAP)",
        "debit_m3_j": debit_m3_j,
        "volume_m3": volume_m3,
        "dco_soluble_sortie_g_m3": g_m3("S_S"),
        "nh4_sortie_g_m3": g_m3("S_NH"),
        "o2_sortie_g_m3": g_m3("S_O"),
        "biomasse_xbh_sortie_g_m3": g_m3("X_BH"),
        "solveur": terme,
    }


def clarification(debit_m3_j: float = 18446.0, fraction_soluble: float = 0.993,
                   fraction_particulaire: float = 0.5192) -> Dict[str, Any]:
    """
    Clarificateur ASM1 (WaterTAP) : sépare effluent (surnageant) et
    underflow (boues). Solveur NLP (IPOPT) requis.
    """
    if debit_m3_j <= 0:
        raise EauxError("débit > 0 requis")
    if not 0.0 < fraction_soluble < 1.0 or not 0.0 < fraction_particulaire < 1.0:
        raise EauxError("fractions de partage dans ]0, 1[")
    try:
        from pyomo.environ import ConcreteModel, value, units
        from idaes.core import FlowsheetBlock
        from idaes.core.util.model_statistics import degrees_of_freedom
        from idaes.models.unit_models.separator import SplittingType
        from watertap.property_models.unit_specific.activated_sludge.asm1_properties import (
            ASM1ParameterBlock)
        from watertap.unit_models import Clarifier
        from watertap.core.solvers import get_solver
    except ImportError as e:
        raise EauxError("WaterTAP/Pyomo non installé : uv pip install watertap pyomo") from e

    solubles = ["H2O", "S_I", "S_S", "S_O", "S_NO", "S_NH", "S_ND", "S_ALK"]
    particulaires = ["X_I", "X_S", "X_BH", "X_BA", "X_P", "X_ND"]
    m = ConcreteModel()
    m.fs = FlowsheetBlock(dynamic=False)
    m.fs.properties = ASM1ParameterBlock()
    m.fs.unit = Clarifier(property_package=m.fs.properties,
                          outlet_list=["underflow", "effluent"],
                          split_basis=SplittingType.componentFlow)
    u = m.fs.unit
    u.inlet.temperature.fix(298.15 * units.K)
    u.inlet.pressure.fix(1 * units.atm)
    u.inlet.flow_vol.fix(debit_m3_j * units.m**3 / units.day)
    for comp, c in _CONC_ASM1.items():
        u.inlet.conc_mass_comp[0, comp].fix(c * units.g / units.m**3)
    u.inlet.conc_mass_comp[0, "X_BA"].fix(1e-3 * units.g / units.m**3)
    u.inlet.conc_mass_comp[0, "X_P"].fix(1e-3 * units.g / units.m**3)
    u.inlet.alkalinity[0].fix(7 * units.mol / units.m**3)
    for comp in solubles:
        u.split_fraction[0, "effluent", comp].fix(fraction_soluble)
    for comp in particulaires:
        u.split_fraction[0, "effluent", comp].fix(fraction_particulaire)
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

    g_m3 = lambda port, c: round(value(port.conc_mass_comp[0, c]), 4)
    return {
        "modele": "Clarifier ASM1 (WaterTAP)",
        "debit_m3_j": debit_m3_j,
        "effluent_dco_soluble_g_m3": g_m3(u.effluent, "S_S"),
        "effluent_nh4_g_m3": g_m3(u.effluent, "S_NH"),
        "effluent_mes_g_m3": round(g_m3(u.effluent, "X_I") + g_m3(u.effluent, "X_S")
                                    + g_m3(u.effluent, "X_BH") + g_m3(u.effluent, "X_BA")
                                    + g_m3(u.effluent, "X_P"), 4),
        "underflow_mes_g_m3": round(g_m3(u.underflow, "X_I") + g_m3(u.underflow, "X_S")
                                     + g_m3(u.underflow, "X_BH") + g_m3(u.underflow, "X_BA")
                                     + g_m3(u.underflow, "X_P"), 4),
        "solveur": terme,
    }


_CONC_ASM2D = {  # alimentation type bassin ASM2d (g/m3), profil usuel
    "S_I": 30.0, "S_F": 20.0, "S_A": 40.0, "X_I": 100.0, "X_S": 400.0,
    "X_H": 2500.0, "X_AUT": 60.0, "X_PAO": 0.0, "X_PP": 0.0, "X_PHA": 0.0,
    "X_MeOH": 0.0, "X_MeP": 0.0, "X_TSS": 3000.0, "S_O2": 0.0, "S_NO3": 0.0,
    "S_NH4": 25.0, "S_N2": 18.0, "S_PO4": 8.0,
}


def bassin_aeration_asm2d(debit_m3_j: float = 20648.0, volume_m3: float = 1000.0,
                          o2_injecte_g_m3s: float = 2e-3, temperature_c: float = 20.0) -> Dict[str, Any]:
    """
    Bassin d'aération ASM2d (WaterTAP) : inclut déphosphatation biologique
    (X_PAO/X_PP/X_PHA) et nitrification autotrophe (X_AUT). IPOPT requis.
    """
    if debit_m3_j <= 0 or volume_m3 <= 0:
        raise EauxError("débit et volume doivent être > 0")
    try:
        from pyomo.environ import ConcreteModel, value, units
        from idaes.core import FlowsheetBlock
        from idaes.core.util.model_statistics import degrees_of_freedom
        from watertap.property_models.unit_specific.activated_sludge.asm2d_properties import (
            ASM2dParameterBlock)
        from watertap.property_models.unit_specific.activated_sludge.asm2d_reactions import (
            ASM2dReactionParameterBlock)
        from watertap.unit_models import AerationTank
        from watertap.core.solvers import get_solver
    except ImportError as e:
        raise EauxError("WaterTAP/Pyomo non installé : uv pip install watertap pyomo") from e

    m = ConcreteModel()
    m.fs = FlowsheetBlock(dynamic=False)
    m.fs.properties = ASM2dParameterBlock()
    m.fs.reactions = ASM2dReactionParameterBlock(property_package=m.fs.properties)
    m.fs.unit = AerationTank(property_package=m.fs.properties, reaction_package=m.fs.reactions)
    u = m.fs.unit
    u.inlet.flow_vol.fix(debit_m3_j * units.m**3 / units.day)
    u.inlet.temperature.fix((273.15 + temperature_c) * units.K)
    u.inlet.pressure.fix(1 * units.atm)
    for comp, c in _CONC_ASM2D.items():
        u.inlet.conc_mass_comp[0, comp].fix(c * units.g / units.m**3)
    u.inlet.alkalinity.fix(7 * units.mol / units.m**3)
    u.volume.fix(volume_m3)
    u.injection.fix(0)
    u.injection[0, "Liq", "S_O2"].fix(o2_injecte_g_m3s / 1000.0)
    try:
        dof = degrees_of_freedom(m)
        if dof != 0:
            raise EauxError(f"modèle non entièrement spécifié (DDL={dof})")
        solver = get_solver()
        res = solver.solve(m, tee=False)
        terme = str(res.solver.termination_condition)
    except EauxError:
        raise
    except Exception as e:
        raise EauxError(
            "résolution impossible : un solveur NLP (IPOPT) est requis "
            f"(watertap.core.solvers.get_solver) — détail : {e}") from e

    g_m3 = lambda c: round(value(u.outlet.conc_mass_comp[0, c]), 4)
    return {
        "modele": "AerationTank ASM2d (WaterTAP, Bio-P inclus)",
        "debit_m3_j": debit_m3_j,
        "volume_m3": volume_m3,
        "po4_sortie_g_m3": g_m3("S_PO4"),
        "nh4_sortie_g_m3": g_m3("S_NH4"),
        "no3_sortie_g_m3": g_m3("S_NO3"),
        "o2_sortie_g_m3": g_m3("S_O2"),
        "x_pao_sortie_g_m3": g_m3("X_PAO"),
        "solveur": terme,
    }


def echange_ions(debit_m3_s: float = 0.5, conc_cible_kg_m3: float = 1e-6,
                freundlich_n: float = 1.2, bv: float = 18000.0, bv_50: float = 20000.0,
                nombre_colonnes: int = 16, debit_service_m_h: float = 15.0,
                c_norm: float = 0.25) -> Dict[str, Any]:
    """
    Échange d'ions 0D (WaterTAP, isotherme de Freundlich, ion cible Cl-,
    régénérant NaOH) : capacité de résine utilisée/inutilisée, volumes de lit.
    Solveur NLP (IPOPT) requis.
    """
    if debit_m3_s <= 0 or conc_cible_kg_m3 <= 0 or nombre_colonnes <= 0:
        raise EauxError("débit, concentration et nombre de colonnes > 0 requis")
    try:
        from pyomo.environ import ConcreteModel, value
        from idaes.core import FlowsheetBlock
        from idaes.core.util.model_statistics import degrees_of_freedom
        from watertap.property_models.multicomp_aq_sol_prop_pack import MCASParameterBlock
        from watertap.unit_models import IonExchange0D
        from watertap.core.solvers import get_solver
    except ImportError as e:
        raise EauxError("WaterTAP/Pyomo non installé : uv pip install watertap pyomo") from e

    ion = "Cl_-"
    m = ConcreteModel()
    m.fs = FlowsheetBlock(dynamic=False)
    m.fs.properties = MCASParameterBlock(
        solute_list=[ion],
        diffusivity_data={("Liq", ion): 1e-9},
        mw_data={"H2O": 0.018, ion: 35.45e-3},
        charge={ion: -1},
    )
    m.fs.unit = ix = IonExchange0D(
        property_package=m.fs.properties,
        target_ion=ion,
        isotherm="freundlich",
        regenerant="NaOH",
        hazardous_waste=True,
    )
    ix.freundlich_n.fix(freundlich_n)
    ix.bv_50.fix(bv_50)
    ix.bv.fix(bv)
    ix.resin_bulk_dens.fix(0.72)
    ix.bed_porosity.fix()
    ix.vel_bed.fix(6.15e-3)
    ix.resin_diam.fix(6.75e-4)
    ix.number_columns.fix(nombre_colonnes)
    ix.service_flow_rate.fix(debit_service_m_h)
    ix.c_norm.fix(c_norm)
    try:
        ix.process_flow.properties_in.calculate_state(
            var_args={
                ("flow_vol_phase", "Liq"): debit_m3_s,
                ("conc_mass_phase_comp", ("Liq", ion)): conc_cible_kg_m3,
                ("pressure", None): 101325,
                ("temperature", None): 298,
            },
            hold_state=True,
        )
        ix.process_flow.properties_in[0].flow_mass_phase_comp[...]
        ix.process_flow.properties_out[0].flow_mass_phase_comp[...]
        ix.regeneration_stream[0].flow_mass_phase_comp[...]
        dof = degrees_of_freedom(m)
        if dof != 0:
            raise EauxError(f"modèle non entièrement spécifié (DDL={dof})")
        solver = get_solver()
        res = solver.solve(m, tee=False)
        terme = str(res.solver.termination_condition)
    except EauxError:
        raise
    except Exception as e:
        raise EauxError(
            "résolution impossible : un solveur NLP (IPOPT) est requis "
            f"(watertap.core.solvers.get_solver) — détail : {e}") from e

    return {
        "modele": "IonExchange0D Freundlich (WaterTAP, ion Cl-, régénérant NaOH)",
        "debit_m3_s": debit_m3_s,
        "conc_cible_kg_m3": conc_cible_kg_m3,
        "capacite_resine_eq": round(value(ix.resin_eq_capacity), 6),
        "capacite_resine_inutilisee": round(value(ix.resin_unused_capacity), 6),
        "bv": bv,
        "solveur": terme,
    }
