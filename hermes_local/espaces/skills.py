"""
Registre de "skills" (outils appelables) de Hermes Local.

Chaque skill expose : nom, description, schéma de paramètres et un handler.
Le champ `write` indique si le skill modifie l'état local : les skills
 d'écriture ne sont jamais exposés par l'API locale tant que
Config.LOCAL_API_ALLOW_WRITE est False.

Extension : ajouter une entrée dans BUILTIN_SKILLS (handler Python local).

Compatibilité : Python 3.12+
"""

import logging
from dataclasses import dataclass, field
from typing import Any, Callable, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class Skill:
    nom: str
    description: str
    params: Dict[str, str] = field(default_factory=dict)  # nom -> type ("str", "int", ...)
    write: bool = False
    handler: Optional[Callable[..., Any]] = None
    confiance: int = 0  # 0 = pas de fiche_calcul ; 1-4 = niveau (voir core.fiche)
    alias: Dict[str, str] = field(default_factory=dict)  # ancien nom -> nouveau nom (déprécié)

    def to_dict(self) -> Dict[str, Any]:
        return {
            "nom": self.nom,
            "description": self.description,
            "params": self.params,
            "write": self.write,
            "confiance": self.confiance,
        }


def _skill_kb_ask(question: str, top_k: int = 3) -> Dict[str, Any]:
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    reponse, source = KnowledgeBase().ask(question, top_k=top_k)
    return {"reponse": reponse, "source": source}


def _skill_kb_search(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    from hermes_local.knowledge.knowledge_base import KnowledgeBase
    return KnowledgeBase().search(query, top_k=top_k)


def _skill_recherche(query: str, top_k: int = 10) -> List[Dict[str, Any]]:
    from hermes_local.knowledge.recherche import search_all
    return search_all(query, top_k=top_k)


def _skill_taches_list(statut: str = "", top: int = 20) -> List[Dict[str, Any]]:
    from hermes_local.espaces.taches import TaskManager
    return [t.to_dict() for t in TaskManager().list(statut=statut or None)[:top]]


def _skill_taches_add(titre: str, priorite: str = "moyenne",
                      echeance: str = "", tags: str = "") -> Dict[str, Any]:
    from hermes_local.espaces.taches import TaskManager
    t = TaskManager().add(
        titre=titre, priorite=priorite, echeance=echeance or None,
        tags=[x.strip() for x in tags.split(",") if x.strip()], source="skill"
    )
    return t.to_dict()


def _skill_agenda_list(jours: int = 7) -> List[Dict[str, Any]]:
    from hermes_local.espaces.agenda import AgendaManager
    return [e.to_dict() for e in AgendaManager().prochains(jours=jours)]


def _skill_agenda_add(titre: str, debut: str, fin: str = "", lieu: str = "") -> Dict[str, Any]:
    from hermes_local.espaces.agenda import AgendaManager
    return AgendaManager().add(titre=titre, debut=debut, fin=fin or None, lieu=lieu).to_dict()


def _skill_contacts_search(query: str) -> List[Dict[str, Any]]:
    from hermes_local.espaces.contacts import ContactManager
    return [{k: v for k, v in c.items() if not k.startswith("_")} for c in ContactManager().search(query)]


def _skill_translate(text: str, lang: str = "en-fr") -> Dict[str, Any]:
    from hermes_local.core.ia_local import ia_manager
    from_lang, to_lang = lang.split("-")
    traduction, sources = ia_manager.translate_document(text, from_lang, to_lang)
    return {"traduction": traduction, "source": ",".join(sources) if sources else "unavailable"}


def _skill_memoire_recall(query: str, top_k: int = 5) -> List[Dict[str, Any]]:
    from hermes_local.espaces.memoire import MemoireManager
    return MemoireManager().recall(query, top_k=top_k)


def _skill_memoire_add(texte: str, categorie: str = "fait", importance: int = 3) -> Dict[str, Any]:
    from hermes_local.espaces.memoire import MemoireManager
    return MemoireManager().remember(texte, categorie=categorie, importance=importance).to_dict()


def _skill_dashboard() -> Dict[str, Any]:
    from hermes_local.espaces.dashboard import metrics
    return metrics()


def _skill_ner(text: str) -> Dict[str, Any]:
    from hermes_local.knowledge.ner import extract_entities
    return extract_entities(text, use_ia=False)


def _skill_relecture(text: str, niveau: str = "correct") -> Dict[str, Any]:
    from hermes_local.knowledge.relecture import relire
    corrige, source = relire(text, niveau=niveau)
    return {"corrige": corrige, "source": source}


def _skill_office_assist(consigne: str, selection: str = "") -> Dict[str, Any]:
    from hermes_local.interfaces.office_addin import assist
    reponse, source = assist(consigne, selection=selection)
    return {"reponse": reponse, "source": source}


def _skill_chimie_masse(formule: str) -> Dict[str, Any]:
    from hermes_local.core.chimie import masse_molaire
    return masse_molaire(formule)


def _skill_chimie_equilibrer(equation: str) -> Dict[str, Any]:
    from hermes_local.core.chimie import equilibrer
    return equilibrer(equation)


def _skill_chimie_limitant(equation: str, quantites: str = "", unite: str = "mol") -> Dict[str, Any]:
    from hermes_local.core.chimie import reactif_limitant
    q = {}
    for paire in (quantites or "").split(","):
        if "=" in paire:
            f, v = paire.split("=", 1)
            q[f.strip()] = float(v.strip())
    return reactif_limitant(equation, q, unite=unite)


def _skill_chimie_smiles(smiles: str) -> Dict[str, Any]:
    from hermes_local.core.chimie import smiles_info
    return smiles_info(smiles)


def _skill_eaux_depassement(parametre: str, mesure_mg_l: float, limite_mg_l: float,
                            formule: str = "") -> Dict[str, Any]:
    from hermes_local.espaces.eaux import depassement
    return depassement(parametre, mesure_mg_l, limite_mg_l, formule=formule)


def _skill_eaux_bilan(debit_m3_j: float, concentrations: str = "") -> Dict[str, Any]:
    from hermes_local.espaces.eaux import bilan_charges
    c = {}
    for paire in (concentrations or "").split(","):
        if "=" in paire:
            p, v = paire.split("=", 1)
            c[p.strip()] = float(v.strip())
    return bilan_charges(debit_m3_j, c)


def _skill_eaux_dose(equation: str, cible: str, reactif: str, mesure_mg_l: float,
                     limite_mg_l: float, debit_m3_j: float) -> Dict[str, Any]:
    from hermes_local.espaces.eaux import dose_reactif
    return dose_reactif(equation, cible, reactif, mesure_mg_l, limite_mg_l, debit_m3_j)


def _skill_eaux_comparer(poids: str = "") -> Dict[str, Any]:
    from hermes_local.espaces.eaux import comparer_filieres
    p = {}
    for paire in (poids or "").split(","):
        if "=" in paire:
            c, v = paire.split("=", 1)
            p[c.strip()] = float(v.strip())
    return comparer_filieres(p)


def _skill_eaux_osmose(debit_kg_s: float = 1.0, salinite_g_l: float = 35.0,
                       pression_feed_bar: float = 50.0, aire_m2: float = 50.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_watertap import osmose_inverse
    return osmose_inverse(debit_kg_s=debit_kg_s, salinite_g_l=salinite_g_l,
                         pression_feed_bar=pression_feed_bar, aire_m2=aire_m2)


def _skill_eaux_nanofiltration(debit_kg_s: float = 1.0, salinite_g_l: float = 10.0,
                               pression_feed_bar: float = 10.0, recovery: float = 0.5,
                               aire_m2: float = 500.0, rejet_nacl: float = 0.5) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_watertap import nanofiltration
    return nanofiltration(debit_kg_s=debit_kg_s, salinite_g_l=salinite_g_l,
                          pression_feed_bar=pression_feed_bar, recovery=recovery,
                          aire_m2=aire_m2, rejet_nacl=rejet_nacl)


def _skill_eaux_digestion(debit_m3_j: float = 170.0, volume_liquide_m3: float = 3400.0,
                          volume_gaz_m3: float = 300.0, temperature_c: float = 35.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_watertap import digestion_anaerobie
    return digestion_anaerobie(debit_m3_j=debit_m3_j, volume_liquide_m3=volume_liquide_m3,
                                volume_gaz_m3=volume_gaz_m3, temperature_c=temperature_c)


def _skill_eaux_aeration(debit_m3_j: float = 20648.0, volume_m3: float = 500.0,
                         o2_injecte_g_m3s: float = 2e-3, temperature_c: float = 35.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_watertap import bassin_aeration
    return bassin_aeration(debit_m3_j=debit_m3_j, volume_m3=volume_m3,
                           o2_injecte_g_m3s=o2_injecte_g_m3s, temperature_c=temperature_c)


def _skill_eaux_clarification(debit_m3_j: float = 18446.0, fraction_soluble: float = 0.993,
                              fraction_particulaire: float = 0.5192) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_watertap import clarification
    return clarification(debit_m3_j=debit_m3_j, fraction_soluble=fraction_soluble,
                         fraction_particulaire=fraction_particulaire)


BUILTIN_SKILLS: Dict[str, Skill] = {
    s.nom: s for s in [
        Skill("kb_ask", "Pose une question à la base de connaissances (RAG local)",
              {"question": "str", "top_k": "int"}, False, _skill_kb_ask),
        Skill("kb_search", "Recherche sémantique dans la base de connaissances",
              {"query": "str", "top_k": "int"}, False, _skill_kb_search),
        Skill("recherche", "Recherche globale unifiée (kb, mémoire, tâches, notes, agenda, contacts, projets)",
              {"query": "str", "top_k": "int"}, False, _skill_recherche),
        Skill("taches_list", "Liste les tâches (espace privé)",
              {"statut": "str", "top": "int"}, False, _skill_taches_list),
        Skill("taches_add", "Ajoute une tâche", {"titre": "str", "priorite": "str", "echeance": "str", "tags": "str"},
              True, _skill_taches_add),
        Skill("agenda_list", "Prochains événements de l'agenda", {"jours": "int"}, False, _skill_agenda_list),
        Skill("agenda_add", "Ajoute un événement à l'agenda",
              {"titre": "str", "debut": "str", "fin": "str", "lieu": "str"}, True, _skill_agenda_add),
        Skill("contacts_search", "Recherche dans les contacts", {"query": "str"}, False, _skill_contacts_search),
        Skill("translate", "Traduit un texte (local d'abord)", {"text": "str", "lang": "str"}, False, _skill_translate),
        Skill("memoire_recall", "Retrouve des mémoires pertinentes", {"query": "str", "top_k": "int"},
              False, _skill_memoire_recall),
        Skill("memoire_add", "Mémorise un fait/préférence", {"texte": "str", "categorie": "str", "importance": "int"},
              True, _skill_memoire_add),
        Skill("dashboard", "Métriques d'usage locales", {}, False, _skill_dashboard),
        Skill("ner", "Extraction d'entités (dates, montants, emails...) d'un texte",
              {"text": "str"}, False, _skill_ner),
        Skill("relecture", "Corrige/relis un texte en local", {"text": "str", "niveau": "str"}, False, _skill_relecture),
        Skill("office_assist", "Applique une consigne sur la sélection d'un document Office (complément task pane)",
              {"consigne": "str", "selection": "str"}, False, _skill_office_assist),
        Skill("chimie_masse", "Masse molaire (g/mol) exacte d'une formule chimique (ChemPy)",
              {"formule": "str"}, False, _skill_chimie_masse),
        Skill("chimie_equilibrer", "Équilibre une équation chimique 'A + B -> C' (ChemPy)",
              {"equation": "str"}, False, _skill_chimie_equilibrer),
        Skill("chimie_limitant", "Réactif limitant et avancement max d'une réaction (ChemPy)",
              {"equation": "str", "quantites": "str", "unite": "str"}, False, _skill_chimie_limitant),
        Skill("chimie_smiles", "Valide un SMILES : formule, masse molaire, structure (RDKit)",
              {"smiles": "str"}, False, _skill_chimie_smiles),
        Skill("eaux_depassement", "Compare une mesure à une limite de rejet (ratio, écart, mmol/L)",
              {"parametre": "str", "mesure_mg_l": "float", "limite_mg_l": "float", "formule": "str"},
              False, _skill_eaux_depassement),
        Skill("eaux_bilan", "Charges polluantes journalières (kg/j) d'un débit et de concentrations",
              {"debit_m3_j": "float", "concentrations": "str"}, False, _skill_eaux_bilan),
        Skill("eaux_dose", "Dose théorique de réactif (kg/j) pour ramener un polluant sous sa limite (stœchiométrie vérifiée)",
              {"equation": "str", "cible": "str", "reactif": "str", "mesure_mg_l": "float",
               "limite_mg_l": "float", "debit_m3_j": "float"}, False, _skill_eaux_dose),
        Skill("eaux_comparer", "Compare les filières de traitement biologique selon des poids de critères",
              {"poids": "str"}, False, _skill_eaux_comparer),
        Skill("eaux_osmose", "Modèle d'osmose inverse 0D (WaterTAP) : perméat, rétentat, récupération",
              {"debit_kg_s": "float", "salinite_g_l": "float", "pression_feed_bar": "float",
               "aire_m2": "float"}, False, _skill_eaux_osmose),
        Skill("eaux_nanofiltration", "Modèle de nanofiltration 0D (WaterTAP, ions Na+/Cl-) : rejet, perméat, rétentat",
              {"debit_kg_s": "float", "salinite_g_l": "float", "pression_feed_bar": "float",
               "recovery": "float", "aire_m2": "float", "rejet_nacl": "float"}, False, _skill_eaux_nanofiltration),
        Skill("eaux_digestion", "Digesteur anaérobie ADM1 (WaterTAP) : production de biogaz CH4, DCO de sortie",
              {"debit_m3_j": "float", "volume_liquide_m3": "float", "volume_gaz_m3": "float",
               "temperature_c": "float"}, False, _skill_eaux_digestion),
        Skill("eaux_aeration", "Bassin d'aération ASM1 (WaterTAP) : DCO/NH4/O2/biomasse en sortie",
              {"debit_m3_j": "float", "volume_m3": "float", "o2_injecte_g_m3s": "float",
               "temperature_c": "float"}, False, _skill_eaux_aeration),
        Skill("eaux_clarification", "Clarificateur ASM1 (WaterTAP) : qualité effluent vs boues (underflow)",
              {"debit_m3_j": "float", "fraction_soluble": "float", "fraction_particulaire": "float"},
              False, _skill_eaux_clarification),
    ]
}


CONFIANCE_PAR_SKILL: Dict[str, int] = {
    # couche 1 (fondation) : stœchiométrie / identifications exactes
    "chimie_masse": 1, "chimie_equilibrer": 1, "chimie_limitant": 1, "chimie_smiles": 1,
}

for _nom, _niveau in CONFIANCE_PAR_SKILL.items():
    if _nom in BUILTIN_SKILLS:
        BUILTIN_SKILLS[_nom].confiance = _niveau


class SkillsError(Exception):
    """Erreur de skill (inconnu, paramètres invalides)."""


def list_skills(inclure_write: bool = True) -> List[Dict[str, Any]]:
    """Liste les skills enregistrés."""
    skills = [s.to_dict() for s in BUILTIN_SKILLS.values()]
    if not inclure_write:
        skills = [s for s in skills if not s["write"]]
    return sorted(skills, key=lambda s: s["nom"])


def get_skill(nom: str) -> Skill:
    if nom not in BUILTIN_SKILLS:
        raise SkillsError(f"Skill inconnu : {nom} (voir `skills list`)")
    return BUILTIN_SKILLS[nom]


def run_skill(nom: str, params: Optional[Dict[str, Any]] = None,
              allow_write: bool = True) -> Dict[str, Any]:
    """
    Exécute un skill avec des paramètres.
    Refuse les skills d'écriture si allow_write=False (défense en profondeur,
    ex: API locale en lecture seule).
    """
    from hermes_local.core.fiche import fiche_calcul, unite_reconnue
    skill = get_skill(nom)
    if skill.write and not allow_write:
        raise SkillsError(f"Skill '{nom}' en écriture refusé (allow_write=False)")
    if skill.handler is None:
        raise SkillsError(f"Skill '{nom}' sans handler")
    params = dict(params or {})
    deprecies = {}
    for ancien, nouveau in skill.alias.items():
        if ancien in params and nouveau not in params:
            params[nouveau] = params.pop(ancien)
            deprecies[ancien] = nouveau
    for pname, ptype in skill.params.items():
        if not unite_reconnue(pname):
            raise SkillsError(
                f"Paramètre '{pname}' sans suffixe d'unité reconnu "
                f"(ex: _mg_l, _m3_j, _bar) — rejeté pour éviter les erreurs de conversion")
        if pname not in params:
            continue  # laisser le défaut du handler s'appliquer
        if ptype == "int":
            try:
                params[pname] = int(params[pname])
            except (TypeError, ValueError) as e:
                raise SkillsError(f"Paramètre '{pname}' doit être un entier") from e
    try:
        result = skill.handler(**params)
    except SkillsError:
        raise
    except Exception as e:
        logger.error("Skill %s en échec : %s", nom, e)
        raise SkillsError(f"Échec du skill '{nom}' : {e}") from e
    if skill.confiance > 0:
        hypotheses = {"parametres_par_defaut": "voir schéma du skill"}
        if deprecies:
            hypotheses["alias_deprecies"] = deprecies
        result = fiche_calcul(entrees=params, modele=skill.description, resultat=result,
                              confiance=skill.confiance, hypotheses=hypotheses)
    return {"skill": nom, "ok": True, "result": result}
