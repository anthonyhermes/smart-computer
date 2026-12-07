"""
Registre de "skills" (outils appelables) de Hermes Local.

Chaque skill expose : nom, description, schéma de paramètres et un handler.
Le champ `write` indique si le skill modifie l'état local : les skills
 d'écriture ne sont jamais exposés par l'API locale tant que
Config.LOCAL_API_ALLOW_WRITE est False.

Extension : ajouter une entrée dans BUILTIN_SKILLS (handler Python local).

Compatibilité : Python 3.12+
"""

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

logger = logging.getLogger(__name__)


CHAMPS_MANIFESTE_REQUIS = ("nom", "version", "entrypoint", "permissions", "entrees", "sorties")


def validate_manifest(manifest: Dict[str, Any]) -> List[str]:
    """C10 : valide un manifeste de skill (contrat stable). Retourne la liste des erreurs."""
    erreurs = []
    if not isinstance(manifest, dict):
        return ["manifeste non objet"]
    for champ in CHAMPS_MANIFESTE_REQUIS:
        if champ not in manifest:
            erreurs.append(f"champ requis absent: {champ}")
    if "permissions" in manifest and not isinstance(manifest["permissions"], list):
        erreurs.append("permissions doit etre une liste")
    if "version" in manifest and not isinstance(manifest["version"], str):
        erreurs.append("version doit etre une chaine")
    return erreurs


# ---------------------------------------------------------------------------
# C10 P3 : signature Ed25519 des manifests et du registre de skills
# ---------------------------------------------------------------------------
#
# Le contenu signé d'un manifest est son JSON canonique (sort_keys=True) SANS
# le champ "signature". La clé publique Ed25519 (hex, 32 octets) est publiée
# au niveau du registre ("cle_publique") ; chaque entrée peut porter un champ
# optionnel "signature" (hex, 64 octets).


def _manifest_canonique(manifest: Dict[str, Any]) -> bytes:
    """JSON canonique signé d'un manifest : clés triées, champ "signature" exclu."""
    payload = {k: v for k, v in manifest.items() if k != "signature"}
    return json.dumps(payload, sort_keys=True, ensure_ascii=False).encode("utf-8")


def _cle_privee_ed25519(private_key: Any):
    """Normalise une clé privée Ed25519 (objet cryptography, bytes ou hex str)."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    if isinstance(private_key, Ed25519PrivateKey):
        return private_key
    if isinstance(private_key, str):
        private_key = bytes.fromhex(private_key)
    return Ed25519PrivateKey.from_private_bytes(bytes(private_key))


def generer_paire_cles() -> Dict[str, str]:
    """Génère une paire de clés Ed25519 : {"privee_hex": ..., "publique_hex": ...}."""
    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    private_key = Ed25519PrivateKey.generate()
    return {
        "privee_hex": private_key.private_bytes(
            encoding=serialization.Encoding.Raw,
            format=serialization.PrivateFormat.Raw,
            encryption_algorithm=serialization.NoEncryption(),
        ).hex(),
        "publique_hex": cle_publique_hex(private_key),
    }


def cle_publique_hex(private_key: Any) -> str:
    """Déduit la clé publique Ed25519 (hex) d'une clé privée (objet, bytes ou hex)."""
    from cryptography.hazmat.primitives import serialization
    pub = _cle_privee_ed25519(private_key).public_key()
    return pub.public_bytes(
        encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw
    ).hex()


def signer_manifest(manifest: Dict[str, Any], private_key: Any) -> str:
    """Signe un manifest (Ed25519) et retourne la signature en hex.

    Le champ "signature" du manifest est exclu du contenu signé.
    `private_key` : objet Ed25519PrivateKey, bytes (32 octets) ou hex (64 caractères).
    """
    return _cle_privee_ed25519(private_key).sign(_manifest_canonique(manifest)).hex()


def verifier_signature(manifest: Dict[str, Any], signature_hex: str, public_key_hex: str) -> bool:
    """Vérifie la signature Ed25519 d'un manifest. False si signature ou clé invalide."""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    try:
        pub = Ed25519PublicKey.from_public_bytes(bytes.fromhex(public_key_hex))
        pub.verify(bytes.fromhex(signature_hex), _manifest_canonique(manifest))
        return True
    except Exception:
        return False


def signer_registre_data(data: Dict[str, Any], private_key: Any) -> Dict[str, Any]:
    """Signe chaque entrée d'un registre (copie) et pose "cle_publique".

    Chaque entrée reçoit un champ "signature" portant sur son JSON canonique
    sans ce champ ; le registre signé reste vérifiable par verifier_registre.
    """
    import copy
    data = copy.deepcopy(data)
    for e in data.get("skills", []):
        e.pop("signature", None)
        e["signature"] = signer_manifest(e, private_key)
    data["cle_publique"] = cle_publique_hex(private_key)
    return data


FORMAT_PACK = "hermes-skills-pack"


def fabriquer_pack(registre: Dict[str, Any], private_key: Any) -> Dict[str, Any]:
    """Fabrique un pack de skills signé (préparation du dépôt externe hermes-skills).

    Le pack embarque le registre signé, la clé publique et une signature globale
    Ed25519 sur le JSON canonique du pack sans son champ "signature".
    """
    registre_signe = signer_registre_data(registre, private_key)
    pack: Dict[str, Any] = {
        "format": FORMAT_PACK,
        "version": 1,
        "cle_publique": registre_signe.get("cle_publique"),
        "registre": registre_signe,
    }
    pack["signature"] = signer_manifest(pack, private_key)
    return pack


def verifier_pack(pack: Dict[str, Any]) -> Dict[str, Any]:
    """Vérifie un pack signé : signature globale, puis registre embarqué en mode strict."""
    if not isinstance(pack, dict) or pack.get("format") != FORMAT_PACK:
        return {"ok": False, "skills": 0, "pack": False,
                "erreurs": {"pack": [f"format inconnu (attendu {FORMAT_PACK!r})"]}}
    cle = pack.get("cle_publique")
    sig = pack.get("signature")
    if not cle or not sig or not verifier_signature(pack, sig, cle):
        return {"ok": False, "skills": 0, "pack": True,
                "erreurs": {"pack": ["signature globale Ed25519 du pack invalide"]}}
    res = _verifier_registre_data(pack.get("registre", {}), strict=True)
    res["pack"] = True
    return res


def _verifier_registre_data(data: Dict[str, Any], strict: bool = False) -> Dict[str, Any]:
    """Vérifie un registre déjà parsé (contrat + signatures Ed25519 optionnelles).

    Mode legacy (strict=False) : les entrées non signées sont tolérées et marquées
    "non_signe": True. Mode strict : toute entrée non signée est une erreur.
    Une signature présente mais invalide est une erreur dans les deux modes.
    """
    entrees = data.get("skills", [])
    erreurs: Dict[str, List[str]] = {}
    for e in entrees:
        errs = []
        for champ in ("id", "description", "params", "write", "confiance"):
            if champ not in e:
                errs.append(f"champ requis absent: {champ}")
        if "params" in e and not isinstance(e["params"], dict):
            errs.append("params doit etre un objet")
        if "write" in e and not isinstance(e["write"], bool):
            errs.append("write doit etre un booleen")
        if "confiance" in e and not (isinstance(e["confiance"], int) and 0 <= e["confiance"] <= 4):
            errs.append("confiance doit etre un entier 0..4 (0 = meta-outil)")
        if errs:
            erreurs[e.get("id", "?")] = errs
    cle_publique = data.get("cle_publique")
    signatures: Dict[str, Dict[str, Any]] = {}
    non_signe: List[str] = []
    for e in entrees:
        sid = e.get("id", "?")
        sig = e.get("signature")
        if sig and cle_publique:
            valide = verifier_signature(e, sig, cle_publique)
            if valide:
                signatures[sid] = {"signee": True, "valide": True, "non_signe": False}
            else:
                signatures[sid] = {"signee": True, "valide": False, "non_signe": False,
                                   "invalide": True}
                erreurs.setdefault(sid, []).append("signature Ed25519 invalide")
        elif sig:
            signatures[sid] = {"signee": True, "valide": False, "non_signe": False,
                               "invalide": True}
            erreurs.setdefault(sid, []).append(
                "signature présente mais cle_publique absente du registre")
        else:
            non_signe.append(sid)
            signatures[sid] = {"signee": False, "valide": False, "non_signe": True}
            if strict:
                erreurs.setdefault(sid, []).append("entrée non signée (mode strict)")
    return {"ok": not erreurs, "skills": len(entrees), "erreurs": erreurs,
            "strict": strict, "cle_publique": cle_publique,
            "signatures": signatures, "non_signe": non_signe}


def verifier_registre(chemin: Optional[Path] = None, strict: bool = False) -> Dict[str, Any]:
    """C10 : verifie le registre de skills (contrat : id, description, params, write, confiance).

    C10 P3 : vérifie aussi les signatures Ed25519 quand le registre porte une
    "cle_publique" et des "signature" par entrée. Mode legacy (strict=False) :
    les entrées non signées sont tolérées (marquées non_signe=True) ; mode strict :
    elles sont rejetées. Une signature invalide est rejetée dans les deux modes.
    """
    chemin = Path(chemin or (Path(__file__).parent / "skills_registry.json"))
    if not chemin.exists():
        return {"ok": False, "erreurs": [f"registre introuvable: {chemin}"], "skills": 0,
                "strict": strict, "cle_publique": None, "signatures": {}, "non_signe": []}
    data = json.loads(chemin.read_text(encoding="utf-8"))
    return _verifier_registre_data(data, strict=strict)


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


def _skill_eaux_echange_ions(debit_m3_s: float = 0.5, conc_cible_kg_m3: float = 1e-6,
                            nombre_colonnes: int = 16) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_watertap import echange_ions
    return echange_ions(debit_m3_s=debit_m3_s, conc_cible_kg_m3=conc_cible_kg_m3,
                       nombre_colonnes=int(nombre_colonnes))


def _skill_eaux_boues(debit_m3_j: float = 1000.0, mes_in_g_m3: float = 300.0, mes_out_g_m3: float = 20.0,
                      dco_in_g_m3: float = 450.0, dco_out_g_m3: float = 50.0, rendement_y: float = 0.45) -> Dict[str, Any]:
    from hermes_local.espaces.eaux import production_boues
    return production_boues(debit_m3_j, mes_in_g_m3, mes_out_g_m3, dco_in_g_m3, dco_out_g_m3,
                            rendement_y=rendement_y)


def _skill_eaux_coagulation(debit_m3_j: float = 1000.0, dose_mg_l: float = 30.0,
                            reactif: str = "FeCl3") -> Dict[str, Any]:
    from hermes_local.espaces.eaux import dose_coagulant
    return dose_coagulant(debit_m3_j, dose_mg_l, reactif=reactif)


def _skill_eaux_gac(debit_m3_j: float = 1000.0, c0: float = 10.0, ce: float = 1.0,
                    k: float = 5.0, n: float = 2.5) -> Dict[str, Any]:
    from hermes_local.espaces.eaux import gac_freundlich
    return gac_freundlich(debit_m3_j, c0, ce, k=k, n=n)


def _skill_eaux_tour(debit_m3_h: float = 500.0, delta_t: float = 10.0,
                     pertes_evap_pct: float = 1.0, cycles: float = 5.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux import tour_refroidissement
    return tour_refroidissement(debit_m3_h, delta_t, pertes_evap_pct=pertes_evap_pct, cycles=cycles)


def _skill_eaux_chaudiere(durete_th: float = 0.0, salinite_mg_l: float = 100.0,
                          purge_pct: float = 5.0, debit_t_h: float = 1.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux import chaudiere
    return chaudiere(durete_th_mmol=durete_th, salinite_eau_mg_l=salinite_mg_l,
                     purge_pct=purge_pct, debit_vapeur_t_h=debit_t_h)


def _skill_eaux_decanteur(debit_m3_h: float = 100.0, v_hazen: float = 1.0, tsh_min: float = 90.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_dim import decanteur_hazen
    return decanteur_hazen(debit_m3_h, v_hazen, tsh_min)


def _skill_eaux_daf(debit_m3_h: float = 100.0, mes_mg_l: float = 100.0, ratio_as: float = 0.02) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_dim import daf
    return daf(debit_m3_h, mes_mg_l, ratio_as=ratio_as)


def _skill_eaux_floculation(debit_m3_h: float = 100.0, g_s: float = 40.0, t_s: float = 1200.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_dim import floculation
    return floculation(debit_m3_h, g_s, t_s)


def _skill_eaux_pompage(debit_m3_h: float = 100.0, diametre_m: float = 0.3, longueur_m: float = 100.0,
                        hmt_m: float = 20.0, rendement: float = 0.7) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_dim import npsh, pertes_charge, pompage
    return {"pertes_charge": pertes_charge(debit_m3_h, diametre_m, longueur_m),
            "puissance": pompage(debit_m3_h, hmt_m, rendement),
            "npsh": npsh()}


def _skill_eaux_equilibres(ph: float = 7.5, temperature_c: float = 20.0, calcium_mg_l: float = 100.0,
                           tac_mg_l: float = 200.0, tds_mg_l: float = 400.0, metal: str = "Cu") -> Dict[str, Any]:
    from hermes_local.espaces.eaux_dim import lsi_rsi, solubilite_metal
    return {"lsi_rsi": lsi_rsi(ph, temperature_c, calcium_mg_l, tac_mg_l, tds_mg_l),
            "solubilite": solubilite_metal(metal, ph)}


def _skill_eaux_membrane_uf(debit_m3_j: float = 1000.0, flux_lmh: float = 60.0,
                            duree_filtration_min: float = 30.0, duree_retrolavage_min: float = 2.0,
                            ptm_bar: float = 2.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_dim import membrane_uf, permeabilite
    return {"dimensionnement": membrane_uf(debit_m3_j, flux_lmh, duree_filtration_min, duree_retrolavage_min),
            "permeabilite": permeabilite(flux_lmh, ptm_bar)}


def _skill_eaux_desinfection(c_mg_l: float = 1.0, t10_min: float = 20.0, dose_uv_mj_cm2: float = 40.0,
                             uvt_pct: float = 90.0, n_nh4_mg_l: float = 0.5) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_dim import breakpoint_chlore, ct_desinfection, dose_uv
    return {"ct": ct_desinfection(c_mg_l, t10_min), "uv": dose_uv(dose_uv_mj_cm2, uvt_pct),
            "breakpoint": breakpoint_chlore(0.5, n_nh4_mg_l)}


def _skill_eaux_oxygene_opex(aor_kg_j: float = 500.0, debit_m3_j: float = 1000.0,
                             kwh_j: float = 300.0, reactifs_eur_j: float = 20.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_dim import opex_m3, sor_depuis_aor
    return {"aeration": sor_depuis_aor(aor_kg_j),
            "opex": opex_m3(debit_m3_j, kwh_j, reactifs_eur_j=reactifs_eur_j)}


def _skill_eaux_zld(eau_m3_j: float = 100.0, evaporee_m3_j: float = 90.0, tds_mg_l: float = 50000.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_dim import bilan_evaporation, bpe_elevation
    return {"bpe": bpe_elevation(tds_mg_l), "evaporation": bilan_evaporation(eau_m3_j, evaporee_m3_j)}


def _skill_eaux_bio_avance(debit_m3_j: float = 1000.0, dbo5_kg_j: float = 200.0,
                           dbo5_g_m3: float = 200.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_dim import filtres_plantes, mbbr, sbr
    return {"mbbr": mbbr(debit_m3_j, dbo5_kg_j), "filtres_plantes": filtres_plantes(debit_m3_j, dbo5_g_m3),
            "sbr": sbr(debit_m3_j, dbo5_kg_j)}


def _skill_eaux_dtg(debit_moyen_m3_j: float = 1000.0, debit_pointe_m3_j: float = 2500.0,
                    duree_pointe_h: float = 2.0, limite_mg_l: float = 100.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_dim import bassin_tampon, stress_dtg
    return {"tampon": bassin_tampon(debit_moyen_m3_j, debit_pointe_m3_j, duree_pointe_h),
            "stress": stress_dtg(debit_moyen_m3_j, [
                {"nom": "hiver", "concentration": 80.0}, {"nom": "ete", "concentration": 120.0}],
                limite_mg_l=limite_mg_l)}


def _skill_eaux_phreeqc(ph: float = 7.5, temperature_c: float = 20.0, calcium_mg_l: float = 100.0,
                        tac_mg_l: float = 200.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_dim import equilibre_phreeqc
    return equilibre_phreeqc(ph, temperature_c, calcium_mg_l, tac_mg_l)


def _skill_eaux_asm2d(debit_m3_j: float = 20648.0, volume_m3: float = 1000.0,
                      o2_injecte_g_m3s: float = 2e-3, temperature_c: float = 20.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_watertap import bassin_aeration_asm2d
    return bassin_aeration_asm2d(debit_m3_j=debit_m3_j, volume_m3=volume_m3,
                                 o2_injecte_g_m3s=o2_injecte_g_m3s, temperature_c=temperature_c)


def _skill_eaux_fractionnement(dco_tot: float = 450.0, dbo5: float = 200.0, mes: float = 300.0,
                               ntk: float = 40.0, ptot: float = 8.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_dim import fractionnement_dco
    return fractionnement_dco(dco_tot, dbo5, mes, ntk, ptot)


def _skill_eaux_filiere(debit_m3_j: float = 1000.0, dco_entree: float = 450.0,
                        dco_limite: float = 90.0, recyclage_pct: float = 5.0) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_dim import filiere
    return filiere(debit_m3_j, dco_entree, dco_limite_g_m3=dco_limite,
                   fraction_recyclage_pct=recyclage_pct)


def _skill_eaux_coherence_analyse(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_metier import coherence_analyse
    return coherence_analyse(**kw)


def _skill_eaux_conforme(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_metier import conformite_rejet
    return conformite_rejet(**kw)


def _skill_eaux_nutriments(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_metier import nutriments
    return nutriments(**kw)


def _skill_eaux_note_calcul(fiche_json: str = "") -> Dict[str, Any]:
    from hermes_local.espaces.eaux_metier import note_calcul
    return note_calcul(fiche_json)


def _skill_eaux_debitmetrie(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_exploitation import debitmetrie
    return debitmetrie(**kw)


def _skill_eaux_nitrification(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_exploitation import nitrification
    return nitrification(**kw)


def _skill_eaux_denitrification(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_exploitation import denitrification
    return denitrification(**kw)


def _skill_eaux_sulfures(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_exploitation import sulfures
    return sulfures(**kw)


def _skill_eaux_stripping(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_exploitation import stripping
    return stripping(**kw)


def _skill_eaux_jar_test(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_exploitation import jar_test
    return jar_test(**kw)


def _skill_eaux_sensibilite(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_exploitation import sensibilite
    return sensibilite(**kw)


def _skill_eaux_reconciliation(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_exploitation import reconciliation
    return reconciliation(**kw)


def _skill_eaux_consignes_automate(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_exploitation import consignes_automate
    return consignes_automate(**kw)


def _skill_eaux_calage(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_exploitation import calage
    return calage(**kw)


def _skill_eaux_neutralisation(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_exploitation import neutralisation
    if "use_phreeqc" in kw:
        kw["use_phreeqc"] = str(kw["use_phreeqc"]).strip().lower() in ("1", "true", "oui", "yes")
    return neutralisation(**kw)


def _skill_eaux_precipitation(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_exploitation import precipitation_metaux
    return precipitation_metaux(**kw)


def _skill_eaux_speciation(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_exploitation import speciation
    return speciation(**kw)


def _skill_eaux_dynamique(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_phase3 import dynamique
    return dynamique(**kw)


def _skill_eaux_colmatage(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_phase3 import colmatage
    return colmatage(**kw)


def _skill_eaux_incertitude(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_phase3 import incertitude
    return incertitude(**kw)


def _skill_eaux_pinch(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_phase3 import pinch
    return pinch(**kw)


def _skill_eaux_acv(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_phase3 import acv
    return acv(**kw)


def _skill_eaux_archiver(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_phase3 import archiver_fiche
    return archiver_fiche(**kw)


def _skill_eaux_rejouer(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_phase3 import rejouer_fiche
    return rejouer_fiche(**kw)


def _skill_eaux_concevoir(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_phase3 import concevoir
    return concevoir(**kw)


def _skill_eaux_reseau_simple(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_phase3 import reseau_simple
    return reseau_simple(**kw)


def _skill_eaux_report(fiche_json: str = "", format_sortie: str = "html") -> Dict[str, Any]:
    from hermes_local.espaces.eaux_report import rapport_html, rapport_pdf, ReportError
    if format_sortie == "pdf":
        return rapport_pdf(fiche_json)
    return rapport_html(fiche_json)


def _skill_eaux_crosscheck(skill_id: str = "eaux_aeration", modele_alt: str = "qsdsan") -> Dict[str, Any]:
    from hermes_local.espaces.skills import run_skill
    base = run_skill(skill_id, {})
    if modele_alt == "qsdsan":
        try:
            import qsdsan  # noqa: F401
        except ImportError as e:
            raise SkillsError(
                "qsdsan non installé : pip install qsdsan (fallback pur Python, sans IPOPT)") from e
        return {"skill": skill_id, "watertap": base["result"].get("resultat", base["result"]),
                "alternatif": "qsdsan disponible — comparaison à implémenter par cas"}
    if modele_alt == "asm2dbsm2":
        try:
            import asm2dbsm2  # noqa: F401
        except ImportError as e:
            raise SkillsError("asm2dbsm2 non installé : pip install asm2dbsm2") from e
        return {"skill": skill_id, "watertap": base["result"].get("resultat", base["result"]),
                "alternatif": "asm2dbsm2 disponible — comparaison à implémenter par cas"}
    raise SkillsError(f"moteur alternatif inconnu : {modele_alt} (qsdsan|asm2dbsm2)")


def _skill_eaux_balayage(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_phase3 import balayage
    return balayage(**kw)


def _skill_eaux_rejeu_site(**kw) -> Dict[str, Any]:
    from hermes_local.espaces.eaux_phase3 import lister_fiches_site
    return lister_fiches_site(**kw)


def _confiance_balayage(params: Dict[str, Any]) -> int:
    from hermes_local.espaces.skills import CONFIANCE_PAR_SKILL
    return CONFIANCE_PAR_SKILL.get(str(params.get("skill_id", "")), 4)


def _skill_eaux_selectionner_domaine(domaine: str = "", cas_usage: str = "",
                                     confiance_max: int = 4) -> Dict[str, Any]:
    from hermes_local.espaces.registry import domaine_disponible
    return domaine_disponible(domaine, cas_usage, confiance_max)


def _skill_eaux_ingerer_labo(chemin_fichier: str = "", id_site: str = "", forcer: str = "false") -> Dict[str, Any]:
    from hermes_local.espaces.eaux_ingestion import ingerer_labo
    return ingerer_labo(chemin_fichier, id_site, forcer)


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
        Skill("eaux_echange_ions", "Résine échangeuse d'ions 0D Freundlich (WaterTAP) : capacité résine, BV",
              {"debit_m3_s": "float", "conc_cible_kg_m3": "float", "nombre_colonnes": "int"},
              False, _skill_eaux_echange_ions),
        Skill("eaux_boues", "Production de boues (kg MS/j) : MES retenues + rendement x DCO éliminée",
              {"debit_m3_j": "float", "mes_in_g_m3": "float", "mes_out_g_m3": "float", "dco_in_g_m3": "float",
               "dco_out_g_m3": "float", "rendement_y": "float"}, False, _skill_eaux_boues),
        Skill("eaux_coagulation", "Consommation de coagulant (kg/j), masse molaire vérifiée (ChemPy)",
              {"debit_m3_j": "float", "dose_mg_l": "float", "reactif": "str"}, False, _skill_eaux_coagulation),
        Skill("eaux_gac", "Dimensionnement charbon actif (isotherme Freundlich) : masse GAC, durée de vie",
              {"debit_m3_j": "float", "c0": "float", "ce": "float", "k": "float", "n": "float"},
              False, _skill_eaux_gac),
        Skill("eaux_tour", "Tour de refroidissement : évaporation, purge, appoint (cycles de concentration)",
              {"debit_m3_h": "float", "delta_t": "float", "pertes_evap_pct": "float", "cycles": "float"},
              False, _skill_eaux_tour),
        Skill("eaux_chaudiere", "Eau de chaudière : dureté, sels apportés, débit de purge",
              {"durete_th": "float", "salinite_mg_l": "float", "purge_pct": "float", "debit_t_h": "float"},
              False, _skill_eaux_chaudiere),
        Skill("eaux_decanteur", "Décanteur : surface (vitesse de Hazen), volume (TSH), hauteur",
              {"debit_m3_h": "float", "v_hazen": "float", "tsh_min": "float"}, False, _skill_eaux_decanteur),
        Skill("eaux_daf", "Flottation DAF : ratio A/S, débit d'air (Nm3/h), débit de pressurisation",
              {"debit_m3_h": "float", "mes_mg_l": "float", "ratio_as": "float"}, False, _skill_eaux_daf),
        Skill("eaux_floculation", "Cuve de floculation : volume, gradient G, critère de Camp G*t",
              {"debit_m3_h": "float", "g_s": "float", "t_s": "float"}, False, _skill_eaux_floculation),
        Skill("eaux_pompage", "Pertes de charge (Darcy), puissance pompe (HMT), NPSH",
              {"debit_m3_h": "float", "diametre_m": "float", "longueur_m": "float", "hmt_m": "float",
               "rendement": "float"}, False, _skill_eaux_pompage),
        Skill("eaux_equilibres", "LSI/RSI (entartrage), solubilité hydroxydes métalliques vs pH",
              {"ph": "float", "temperature_c": "float", "calcium_mg_l": "float", "tac_mg_l": "float",
               "tds_mg_l": "float", "metal": "str"}, False, _skill_eaux_equilibres),
        Skill("eaux_membrane_uf", "UF/MF/MBR : surface via flux net LMH (rétrolavages/CEB), Lp, PTM",
              {"debit_m3_j": "float", "flux_lmh": "float", "duree_filtration_min": "float",
               "duree_retrolavage_min": "float", "ptm_bar": "float"}, False, _skill_eaux_membrane_uf),
        Skill("eaux_desinfection", "C.t (T10), breakpoint chlore (azote en N-NH4), dose UV/UVT",
              {"c_mg_l": "float", "t10_min": "float", "dose_uv_mj_cm2": "float", "uvt_pct": "float",
               "n_nh4_mg_l": "float"}, False, _skill_eaux_desinfection),
        Skill("eaux_oxygene_opex", "AOR->SOR, débit air surpresseurs, OPEX €/m3",
              {"aor_kg_j": "float", "debit_m3_j": "float", "kwh_j": "float", "reactifs_eur_j": "float"},
              False, _skill_eaux_oxygene_opex),
        Skill("eaux_zld", "ZLD thermique : BPE, bilan évaporation, puissance CMV",
              {"eau_m3_j": "float", "evaporee_m3_j": "float", "tds_mg_l": "float"}, False, _skill_eaux_zld),
        Skill("eaux_bio_avance", "MBBR (charge surfacique), filtres plantés (m²/EH), SBR (cycles)",
              {"debit_m3_j": "float", "dbo5_kg_j": "float", "dbo5_g_m3": "float"}, False, _skill_eaux_bio_avance),
        Skill("eaux_dtg", "Régime dynamique : bassin tampon anti-pointe + stress-test DTG multi-scénarios",
              {"debit_moyen_m3_j": "float", "debit_pointe_m3_j": "float", "duree_pointe_h": "float",
               "limite_mg_l": "float"}, False, _skill_eaux_dtg),
        Skill("eaux_phreeqc", "Équilibre aqueux réel par moteur PHREEQC (via phreeqpython, base phreeqc.dat) : pH, pe, LSI, RSI, tendance",
              {"ph": "float", "temperature_c": "float", "calcium_mg_l": "float", "tac_mg_l": "float"},
              False, _skill_eaux_phreeqc),
        Skill("eaux_aeration_asm2d", "Bassin d'aération ASM2d (WaterTAP) : Bio-P (PO4), NH4, NO3, PAO",
              {"debit_m3_j": "float", "volume_m3": "float", "o2_injecte_g_m3s": "float",
               "temperature_c": "float"}, False, _skill_eaux_asm2d),
        Skill("eaux_fractionnement", "Fractionne DCO/DBO5/MES/NTK/P en vecteur d'état ASM2d (ATV/STOWA, conservation de masse)",
              {"dco_tot": "float", "dbo5": "float", "mes": "float", "ntk": "float", "ptot": "float"},
              False, _skill_eaux_fractionnement),
        Skill("eaux_filiere", "Orchestrateur de filière : passes itératives avec recyclage en tête, OPEX agrégé",
              {"debit_m3_j": "float", "dco_entree": "float", "dco_limite": "float", "recyclage_pct": "float"},
              False, _skill_eaux_filiere),
        Skill("eaux_coherence_analyse", "Audit physico-chimique d'un bulletin d'analyse (balance ionique, ratios DCO/DBO5/NTK/P, conductivité)",
              {"ca_mg_l": "float", "mg_mg_l": "float", "na_mg_l": "float", "k_mg_l": "float",
               "hco3_mg_l": "float", "so4_mg_l": "float", "cl_mg_l": "float", "no3_mg_l": "float",
               "dco_mg_l": "float", "dbo5_mg_l": "float", "ntk_mg_l": "float", "n_nh4_mg_l": "float",
               "ptot_mg_l": "float", "po4_mg_l": "float", "mes_mg_l": "float", "conduc_mes_us_cm": "float",
               "lq_mg_l": "float", "convention_lq": "str", "lqs_par_parametre": "str",
               "id_site": "str", "point_mesure": "str", "debit_m3_j": "float"},
              False, _skill_eaux_coherence_analyse),
        Skill("eaux_conforme", "Évaluation réglementaire d'un rejet : concentrations vs limites + rendements épuratoires + flux rejetés",
              {"debit_m3_j": "float", "dco_in_mg_l": "float", "dco_out_mg_l": "float",
               "dbo5_in_mg_l": "float", "dbo5_out_mg_l": "float", "mes_in_mg_l": "float",
               "mes_out_mg_l": "float", "limite_dco_mg_l": "float", "limite_dbo5_mg_l": "float",
               "limite_mes_mg_l": "float", "rendement_min_pct": "float"},
              False, _skill_eaux_conforme),
        Skill("eaux_nutriments", "Besoins C/N/P selon ratio cible (ex 100:5:1) : déficits en kg/j à supplémenter",
              {"debit_m3_j": "float", "dbo5_kg_j": "float", "ntk_in_mg_l": "float",
               "ptot_in_mg_l": "float", "ratio_cible": "str"},
              False, _skill_eaux_nutriments),
        Skill("eaux_note_calcul", "Génère une note de calcul Markdown à partir d'une fiche_calcul JSON",
              {"fiche_json": "str"}, False, _skill_eaux_note_calcul),
        Skill("eaux_debitmetrie", "Loi hauteur-débit (déversoir rect/Thomson/Parshall) ou Manning-Strickler en conduite",
              {"ouvrage": "str", "h_m": "float", "b_m": "float", "q_m3_h": "float",
               "ks": "float", "section_m2": "float", "rayon_hyd_m": "float", "pente": "float"},
              False, _skill_eaux_debitmetrie),
        Skill("eaux_nitrification", "Besoins O2 (4,57 g/g N) et alcalinité (7,14 g/g N) pour la nitrification",
              {"debit_m3_j": "float", "n_nh4_in_mg_l": "float", "n_nh4_out_mg_l": "float"},
              False, _skill_eaux_nitrification),
        Skill("eaux_denitrification", "Besoin en carbone externe (méthanol) pour la dénitrification",
              {"debit_m3_j": "float", "no3_in_mg_l": "float", "no3_out_mg_l": "float",
               "dco_methanol_g_g": "float"},
              False, _skill_eaux_denitrification),
        Skill("eaux_sulfures", "Spéciation H2S/HS- selon pH + dose selon filière (fer/aeration/peroxyde/nitrate)",
              {"ph": "float", "s_total_mg_l": "float", "temperature_c": "float",
               "dose_fe_mg_mg": "float", "traitement": "str", "debit_m3_j": "float",
               "titre_peroxyde_pct": "float", "titre_nitrate_pct": "float"},
              False, _skill_eaux_sulfures),
        Skill("eaux_stripping", "Tour de strippage air : NTU = ln(Cin/Cout), hauteur = HTU × NTU",
              {"debit_eau_m3_h": "float", "debit_air_nm3_h": "float", "c_in_mg_l": "float",
               "c_out_mg_l": "float", "htu_m": "float"},
              False, _skill_eaux_stripping),
        Skill("eaux_jar_test", "Dépouillement jar-test : optimum abattement/coût (€/m³)",
              {"doses_mg_l": "str", "abattements_pct": "str", "prix_reactif_eur_kg": "float",
               "debit_m3_j": "float"},
              False, _skill_eaux_jar_test),
        Skill("eaux_sensibilite", "Perturbation ±delta_pct d'un paramètre d'un skill : écart relatif du résultat",
              {"skill_id": "str", "param": "str", "valeur": "float", "delta_pct": "float"},
              False, _skill_eaux_sensibilite),
        Skill("eaux_reconciliation", "Fermeture de bilan mesure vs calcul (Q, DCO) + facteurs correctifs",
              {"q_mes_m3_j": "float", "q_calc_m3_j": "float", "dco_mes_mg_l": "float",
               "dco_calc_mg_l": "float", "tol_pct": "float", "lq_mg_l": "float",
               "convention_lq": "str", "id_site": "str", "point_mesure": "str"},
              False, _skill_eaux_reconciliation),
        Skill("eaux_consignes_automate", "Extrait d'une fiche les seuils/consignes exportables vers la supervision",
              {"fiche_json": "str"}, False, _skill_eaux_consignes_automate),
        Skill("eaux_calage", "Calage borné déterministe (Nelder-Mead pur Python) d'un modèle cinétique asm1_light sur mesures SRT/S-NH4 : RMSE, R² et résidus dans la fiche",
              {"modele": "str", "srt_j": "str", "s_nh4_mes_mg_l": "str", "no3_mes_mg_l": "str",
               "s_nh4_in_mg_l": "float", "max_iter": "int"},
              False, _skill_eaux_calage),
        Skill("eaux_neutralisation", "Dose acide/base pour atteindre un pH cible (fallback stœchio pur, ou titrage PHREEQC)",
              {"debit_m3_j": "float", "ph_in": "float", "ph_cible": "float",
               "alcalinite_mg_l": "float", "reactif": "str", "use_phreeqc": "str"},
              False, _skill_eaux_neutralisation),
        Skill("eaux_precipitation", "Précipitation d'un métal lourd : SI hydroxyde via PHREEQC, ou Ksp fourni",
              {"ph": "float", "metal": "str", "conc_mg_l": "float", "ksp": "float", "debit_m3_j": "float"},
              False, _skill_eaux_precipitation),
        Skill("eaux_speciation", "Spéciation d'une espèce selon le pH via PHREEQC (phreeqpython requis)",
              {"ph": "float", "espece": "str", "conc_tot_mg_l": "float", "temperature_c": "float"},
              False, _skill_eaux_speciation),
        Skill("eaux_dynamique", "Bassin CSTR 1er ordre en transitoire (Euler explicite) : courbe S(t)",
              {"volume_m3": "float", "debit_m3_j": "float", "s_in_mg_l": "float", "k_j": "float",
               "s0_mg_l": "float", "horizon_h": "float", "pas_min": "float"},
              False, _skill_eaux_dynamique),
        Skill("eaux_colmatage", "Lois de Hermia (complet/standard/intermédiaire/gâteau) : fit linéaire + R²",
              {"temps_min": "str", "flux_lmh": "str", "modele": "str"},
              False, _skill_eaux_colmatage),
        Skill("eaux_incertitude", "Enveloppe ±delta_pct sur un paramètre d'un skill (incertitude locale)",
              {"skill_id": "str", "param": "str", "valeur": "float", "delta_pct": "float"},
              False, _skill_eaux_incertitude),
        Skill("eaux_pinch", "Water pinch simplifié : cascade de réutilisation entre procédés",
              {"demandes_m3_j": "str", "concentrations_mg_l": "str", "limite_reuse_mg_l": "float"},
              False, _skill_eaux_pinch),
        Skill("eaux_acv", "ACV screening d'une filière depuis sa fiche (facteurs internes kg CO2e)",
              {"fiche_json": "str"}, False, _skill_eaux_acv),
        Skill("eaux_archiver", "Archive une fiche_calcul dans la base SQLite locale",
              {"fiche_json": "str"}, True, _skill_eaux_archiver),
        Skill("eaux_rejouer", "Relit une fiche archivée par son id_fiche (audit/rejeu)",
              {"id_fiche": "str"}, False, _skill_eaux_rejouer),
        Skill("eaux_concevoir", "Énumération + ranking de filières pour un effluent (abattement DCO requis)",
              {"dco_entree_mg_l": "float", "dco_limite_mg_l": "float", "debit_m3_j": "float",
               "filieres": "str"},
              False, _skill_eaux_concevoir),
        Skill("eaux_reseau_simple", "Perte de charge d'une conduite (Darcy + singulières) — WNTR prévu pour les réseaux",
              {"longueur_m": "float", "diametre_m": "float", "debit_m3_h": "float",
               "rugosite": "float", "nb_coudes": "float"},
              False, _skill_eaux_reseau_simple),
        Skill("eaux_report", "Rapport HTML autonome depuis une fiche_calcul JSON (PDF si weasyprint)",
              {"fiche_json": "str", "format_sortie": "str"}, False, _skill_eaux_report),
        Skill("eaux_crosscheck", "Validation croisée d'un skill WaterTAP avec qsdsan/asm2dbsm2 (import différé)",
              {"skill_id": "str", "modele_alt": "str"}, False, _skill_eaux_crosscheck),
        Skill("eaux_balayage", "Balayage paramétrique 1D d'un skill : tableau plat + bornes + fiches enfants archivées",
              {"skill_id": "str", "param": "str", "valeurs": "str", "id_site": "str", "archiver": "str"},
              False, _skill_eaux_balayage),
        Skill("eaux_rejeu_site", "Rejeu longitudinal : fiches d'un id_site (filtres skill_nom et point_mesure optionnels)",
              {"id_site": "str", "skill_nom": "str", "point_mesure": "str", "limit": "int"},
              False, _skill_eaux_rejeu_site),
        Skill("eaux_selectionner_domaine", "Méta-outil de découverte (routage LLM 2 temps) : signatures des skills d'un domaine/cas d'usage",
              {"domaine": "str", "cas_usage": "str", "confiance_max": "int"},
              False, _skill_eaux_selectionner_domaine),
        Skill("eaux_ingerer_labo", "Ingère un export labo CSV/TSV Sandre : mapping + conversions tracées, coherence_analyse par campagne, reconciliation amont/rejet, archivage SQLite idempotent (SHA-256)",
              {"chemin_fichier": "str", "id_site": "str", "forcer": "str"},
              False, _skill_eaux_ingerer_labo),
    ]
}

# --- lot9 : domaines industriels (skills définis dans espaces/<domaine>_skills.py) ---
# Import tardif : materiaux_skills / automatisme_skills importent Skill depuis ce
# module — la classe Skill est déjà définie à ce point, donc pas de cycle.
import importlib as _importlib

from hermes_local.espaces.materiaux_skills import SKILLS_MATERIAUX
from hermes_local.espaces.electricite_skills import SKILLS_ELECTRICITE
from hermes_local.espaces.automatisme_skills import SKILLS_AUTOMATISME
from hermes_local.espaces.maintenance_skills import SKILLS_MAINTENANCE
from hermes_local.espaces.electromecanique_skills import SKILLS_ELECTROMECANIQUE


def _skill_lot9_depuis_dict(d: Dict[str, Any]) -> Skill:
    """Normalise une définition lot9 au format dict (id/description/params/write/confiance,
    handler ou fonction) en objet Skill."""
    handler = d.get("handler")
    if handler is None:
        fonc = d.get("fonction")
        if isinstance(fonc, str):  # ex: "hermes_local.espaces.electricite.section_minimale"
            mod_name, _, attr = fonc.rpartition(".")
            handler = getattr(_importlib.import_module(mod_name), attr)
        else:
            handler = fonc
    return Skill(nom=d["id"], description=d["description"], params=d.get("params", {}),
                 write=bool(d.get("write", False)), handler=handler,
                 confiance=int(d.get("confiance", 0)))


_SKILLS_LOT9: List[Skill] = [
    s if isinstance(s, Skill) else _skill_lot9_depuis_dict(s)
    for s in (SKILLS_MATERIAUX + SKILLS_ELECTRICITE + SKILLS_AUTOMATISME
              + SKILLS_MAINTENANCE + SKILLS_ELECTROMECANIQUE)
]
BUILTIN_SKILLS.update({s.nom: s for s in _SKILLS_LOT9})

# --- lot9x : 18 modules eaux_* (chantiers C27-C43) ---
# Même pattern que le lot9 : les modules eaux_*_skills n'importent que Skill
# depuis ce module (déjà défini à ce point) — pas de cycle d'import. WNTR /
# PySWMM restent des imports différés dans les handlers (extra `reseaux`).
from hermes_local.espaces.eaux_reglementaire_skills import SKILLS_REGLEMENTAIRE
from hermes_local.espaces.eaux_reseau_skills import SKILLS_RESEAU
from hermes_local.espaces.eaux_assainissement_skills import SKILLS_ASSAINISSEMENT
from hermes_local.espaces.eaux_reseau_bilan_skills import SKILLS_RESEAU_BILAN
from hermes_local.espaces.eaux_supervision_skills import SKILLS_SUPERVISION
from hermes_local.espaces.eaux_energie_skills import SKILLS_ENERGIE
from hermes_local.espaces.eaux_reactifs_skills import SKILLS_REACTIFS
from hermes_local.espaces.eaux_tar_skills import SKILLS_TAR
from hermes_local.espaces.eaux_pretraitement_skills import SKILLS_PRETRAITEMENT
from hermes_local.espaces.eaux_anc_skills import SKILLS_ANC
from hermes_local.espaces.eaux_boues_filiere_skills import SKILLS_EAUX_BOUES_FILIERE
from hermes_local.espaces.eaux_quaternaire_skills import SKILLS_QUATERNAIRE
from hermes_local.espaces.eaux_hse_skills import SKILLS_HSE
from hermes_local.espaces.eaux_reut_skills import SKILLS_REUT
from hermes_local.espaces.eaux_contrats_skills import SKILLS_CONTRATS
from hermes_local.espaces.eaux_esg_skills import SKILLS_ESG
from hermes_local.espaces.eaux_membranes_skills import SKILLS_MEMBRANES
from hermes_local.espaces.eaux_ultrapure_skills import SKILLS_ULTRAPURE
from hermes_local.espaces.eaux_moteurs_skills import SKILLS_MOTEURS

_SKILLS_LOT9X: List[Skill] = [
    s if isinstance(s, Skill) else _skill_lot9_depuis_dict(s)
    for s in (SKILLS_REGLEMENTAIRE + SKILLS_RESEAU + SKILLS_ASSAINISSEMENT
              + SKILLS_RESEAU_BILAN + SKILLS_SUPERVISION + SKILLS_ENERGIE
              + SKILLS_REACTIFS + SKILLS_TAR + SKILLS_PRETRAITEMENT + SKILLS_ANC
              + SKILLS_EAUX_BOUES_FILIERE + SKILLS_QUATERNAIRE + SKILLS_HSE
              + SKILLS_REUT + SKILLS_CONTRATS + SKILLS_ESG + SKILLS_MEMBRANES
              + SKILLS_ULTRAPURE + SKILLS_MOTEURS)
]
BUILTIN_SKILLS.update({s.nom: s for s in _SKILLS_LOT9X})


CONFIANCE_PAR_SKILL: Dict[str, int] = {
    # 1 — stœchiométrie / bilans fermés exacts
    "chimie_masse": 1, "chimie_equilibrer": 1, "chimie_limitant": 1, "chimie_smiles": 1,
    "eaux_bilan": 1, "eaux_depassement": 1, "eaux_coherence_analyse": 1,
    "eaux_conforme": 1, "eaux_nutriments": 1, "eaux_nitrification": 1,
    "eaux_denitrification": 1, "eaux_reconciliation": 1, "eaux_debitmetrie": 1,
    # 2 — thermodynamique / équilibres aqueux (PHREEQC ou constantes validées)
    "eaux_sulfures": 2, "eaux_neutralisation": 2, "eaux_precipitation": 2, "eaux_speciation": 2,
    "eaux_dose": 2,  # défaut prudent ; affiné par réactif via confiance_fn (1 = stœchio pure)
    # 2 — thermodynamique / équilibres aqueux
    "eaux_phreeqc": 2, "eaux_equilibres": 2, "eaux_boues": 2,
    # 3 — dimensionnement préliminaire déterministe / abaques / corrélations
    "eaux_comparer": 3, "eaux_decanteur": 3, "eaux_daf": 3, "eaux_floculation": 3,
    "eaux_pompage": 3, "eaux_membrane_uf": 3, "eaux_desinfection": 3, "eaux_oxygene_opex": 3,
    "eaux_zld": 3, "eaux_bio_avance": 3, "eaux_gac": 3, "eaux_coagulation": 3,
    "eaux_tour": 3, "eaux_chaudiere": 3, "eaux_dtg": 3, "eaux_fractionnement": 3,
    "eaux_stripping": 3, "eaux_jar_test": 3, "eaux_sensibilite": 3, "eaux_consignes_automate": 3,
    "eaux_calage": 3,
    "eaux_dynamique": 3, "eaux_colmatage": 3, "eaux_incertitude": 3, "eaux_pinch": 3,
    "eaux_acv": 3, "eaux_reseau_simple": 3, "eaux_report": 3, "eaux_crosscheck": 4,
    "eaux_balayage": 1, "eaux_rejeu_site": 1,  # orchestrateur : confiance héritée via confiance_fn
    "eaux_ingerer_labo": 1,
    # 4 — modèles physiques/cinétiques non calés sur site (WaterTAP, orchestration)
    "eaux_osmose": 4, "eaux_nanofiltration": 4, "eaux_echange_ions": 4,
    "eaux_aeration": 4, "eaux_aeration_asm2d": 4, "eaux_digestion": 4, "eaux_filiere": 4,
    "eaux_clarification": 4, "eaux_concevoir": 4,
    # lot9 — matériaux (tables embarquées exactes / décision et dimensionnement préliminaires)
    "materiaux_compatibilite_chimique": 1, "materiaux_limites_materiau": 1,
    "materiaux_poids_materiaux": 1, "materiaux_epaisseur_tuyauterie": 3,
    "materiaux_choix_materiau_filiere": 2,
    # lot9 — électricité industrielle (dimensionnement préliminaire déterministe, NFC 15-100)
    "electricite_section": 3, "electricite_chute": 3, "electricite_disjoncteur": 3,
    "electricite_moteur": 3, "electricite_icc": 3, "electricite_neutre": 3,
    "electricite_ip": 3, "electricite_batterie": 3,
    # lot9 — automatisme (conversions exactes / corrélations / modèles non calés)
    "automatisme_capteur_4_20ma": 1, "automatisme_modbus_crc16": 1,
    "automatisme_modbus_convertir": 1, "automatisme_modbus_registres": 2,
    "automatisme_variateur": 2, "automatisme_grafcet": 2, "automatisme_schema": 2,
    "automatisme_pid_ziegler_nichols": 3, "automatisme_pid_simuler": 3,
    # lot9 — maintenance (statistiques historiques / corrélations / optimisation préliminaire)
    "maintenance_mtbf": 1, "maintenance_weibull": 2, "maintenance_preventif_optimal": 3,
    "maintenance_vibration": 2, "maintenance_lubrification": 1,
    "maintenance_plan_preventif": 1, "maintenance_structure_gmao": 1,
    # lot9 — électromécanique (lois exactes / dimensionnement préliminaire)
    "electromec_pompe_puissance": 1, "electromec_npsh": 1,
    "electromec_point_fonctionnement": 3, "electromec_similitude": 1,
    "electromec_reducteur": 1, "electromec_moteur": 3, "electromec_ventilateur": 1,
    "electromec_accouplement": 3,
    # lot9x — C27 réglementaire STEP (bilans/conformité exacts / tableaux indicatifs)
    "eaux_bilan_24h": 1, "eaux_conformite_deru": 1,
    "eaux_rsde": 2, "eaux_calendrier_autosurveillance": 2, "eaux_rapport_annuel": 2,
    # lot9x — C28 réseaux AEP (WNTR/EPANET non calé / synthèse déterministe INP)
    "eaux_epanet_modele": 4, "eaux_schema_directeur": 3,
    # lot9x — assainissement (PySWMM non calé sur site)
    "eaux_pyswmm_modele": 4,
    # lot9x — bilan réseau / ILP-ILV / sectorisation DMA / priorisation fuites
    "eaux_bilan_reseau": 1, "eaux_ilp_ilv": 1, "eaux_sectorisation_dma": 2,
    "eaux_fuites_priorisation": 3,
    # lot9x — supervision (calculs déterministes sur télémesures)
    "eaux_ingerer_telemesure": 1, "eaux_indicateurs_supervision": 1,
    "eaux_alarmes": 1, "eaux_tableau_bord_site": 1,
    # lot9x — énergie STEP / ISO 50001 (bilans déterministes, KPI préliminaires)
    "eaux_bilan_energetique": 3, "eaux_kpi_energie": 3,
    "eaux_iso50001_suivi": 3, "eaux_neutralite_deru2": 3,
    # lot9x — réactifs (stocks/seuils déterministes, FDS embarquées exactes)
    "eaux_stock_prevision": 2, "eaux_seuil_reappro": 2, "eaux_cout_reactifs": 2,
    "eaux_fds": 1,
    # lot9x — TAR tours de refroidissement (tableaux indicatifs / corrélations)
    "eaux_tar_legionelle": 2, "eaux_tar_carnet_sanitaire": 2, "eaux_tar_biocide": 3,
    # lot9x — prétraitement (caractérisation/conventions / dimensionnement préliminaire)
    "eaux_caracteriser_effluent": 2, "eaux_convention_rejet": 2,
    "eaux_bac_a_graisse": 3, "eaux_deshuilage": 3, "eaux_tamisage": 3,
    # lot9x — ANC (dimensionnement préliminaire par abaques)
    "eaux_anc_dimensionner": 3, "eaux_anc_filiere": 3, "eaux_spanc_controle": 3,
    # lot9x — filière boues (bilans/conformité / filière préliminaire)
    "eaux_boues_siccite": 2, "eaux_epandage_conforme": 2, "eaux_boues_pfas": 2,
    "eaux_filiere_boues": 3,
    # lot9x — quaternaire micropolluants (abaques/corrélations préliminaires)
    "eaux_quaternaire_rendement": 3, "eaux_ozonation_dim": 3,
    "eaux_cap_quaternaire": 3, "eaux_deru2_echeancier": 3,
    # lot9x — HSE (tableaux réglementaires indicatifs)
    "eaux_atex_zonage": 2, "eaux_icpe_rubriques": 2,
    "eaux_stockage_dangereux": 2, "eaux_fds_resume": 2,
    # lot9x — REUT (classes de qualité indicatives / bilan / barrières)
    "eaux_reut_classe_qualite": 2, "eaux_reut_barrieres": 2, "eaux_reut_bilan": 3,
    # lot9x — contrats (inventaires déterministes / indicateurs SLA)
    "eaux_equipement_inventaire": 1, "eaux_ot_suivi": 1, "eaux_rpqs": 1,
    "eaux_sla_indicateurs": 2,
    # lot9x — ESG (bilans de prélèvements déterministes / intensités indicatives)
    "eaux_prelevements_bilan": 1, "eaux_intensite_eau": 2, "eaux_esg_indicateurs": 2,
    # lot9x — membranes (normalisation / CIP / diagnostic préliminaires)
    "eaux_membrane_normalisation": 3, "eaux_cip_protocole": 3, "eaux_fouling_diagnostic": 3,
    # lot9x — ultrapure (abaques préliminaires / chaîne non calée)
    "eaux_edi": 3, "eaux_resistivite": 3, "eaux_chaine_ultrapure": 4,
    # moteurs externes (domaines futurs activés, imports différés)
    "eaux_sobol": 3, "eaux_pyeql": 2,
    "eaux_acv_brightway": 4, "eaux_bsm_oracle": 4, "eaux_dwsim": 4,
}

# Cohérence lot9 + lot9x : le niveau déclaré dans CONFIANCE_PAR_SKILL doit être
# celui du module <domaine>_skills.py (source de vérité livrée par le lot).
for _s in _SKILLS_LOT9 + _SKILLS_LOT9X:
    assert CONFIANCE_PAR_SKILL.get(_s.nom) == _s.confiance, (
        f"confiance en dérive pour {_s.nom}: registre={CONFIANCE_PAR_SKILL.get(_s.nom)} "
        f"module={_s.confiance}")

# Confiance de eaux_dose selon le réactif : 1 = stœchiométrie pure (base/acide pur),
# 2 = réactif à basicité/teneur variable (coagulants). Défaut : 2 (prudent).
CONFIANCE_DOSE_PAR_REACTIF: Dict[str, int] = {
    "naoh": 1, "ca(oh)2": 1, "h2so4": 1, "hcl": 1, "nahco3": 1, "caso4": 1,
    "na2co3": 1, "caco3": 1, "mgo": 1, "mg(oh)2": 1, "h3po4": 1,
}


def _confiance_dose(params: Dict[str, Any]) -> int:
    reactif = str(params.get("reactif", "")).strip().lower().replace(" ", "")
    return CONFIANCE_DOSE_PAR_REACTIF.get(reactif, 2)


def _confiance_filiere(params: Dict[str, Any]) -> int:
    # Maillon faible : la filière enchaîne des modèles non calés sur site (niveau 4).
    return max(CONFIANCE_PAR_SKILL.get(n, 4) for n in (
        "eaux_aeration", "eaux_clarification", "eaux_fractionnement", "eaux_depassement"))


for _nom, _niveau in CONFIANCE_PAR_SKILL.items():
    if _nom in BUILTIN_SKILLS:
        BUILTIN_SKILLS[_nom].confiance = _niveau

BUILTIN_SKILLS["eaux_dose"].confiance_fn = _confiance_dose
BUILTIN_SKILLS["eaux_balayage"].confiance_fn = _confiance_balayage
BUILTIN_SKILLS["eaux_filiere"].confiance_fn = _confiance_filiere

ALIAS_PAR_SKILL: Dict[str, Dict[str, str]] = {
    "eaux_boues": {"mes_in": "mes_in_g_m3", "mes_out": "mes_out_g_m3",
                   "dco_in": "dco_in_g_m3", "dco_out": "dco_out_g_m3"},
    "eaux_desinfection": {"nh4_mg_l": "n_nh4_mg_l", "dose_uv_mj": "dose_uv_mj_cm2"},
}
for _nom, _alias in ALIAS_PAR_SKILL.items():
    if _nom in BUILTIN_SKILLS:
        BUILTIN_SKILLS[_nom].alias = _alias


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
    confiance = skill.confiance_fn(params) if skill.confiance_fn else skill.confiance
    if confiance > 0:
        hypotheses = {"parametres_par_defaut": "voir schéma du skill"}
        if deprecies:
            hypotheses["alias_deprecies"] = deprecies
        if skill.confiance_fn:
            hypotheses["confiance_dynamique"] = (
                "niveau calculé selon les paramètres (réactif / maillon faible de la filière)")
        amont = None
        if isinstance(result, dict):
            amont = result.pop("tracabilite_amont_ids", None)
        result = fiche_calcul(entrees=params, modele=skill.description, resultat=result,
                              confiance=confiance, hypotheses=hypotheses,
                              tracabilite_amont=amont or [])
    return {"skill": nom, "ok": True, "result": result}
