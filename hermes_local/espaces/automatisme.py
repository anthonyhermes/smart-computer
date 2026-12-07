"""
Outils déterministes d'automatisme industriel (100 % local, stdlib uniquement, aucun appel LLM).

Couvre les calculs de base du lot 9 (chantier C24) :
- conversion boucle de courant 4-20 mA <-> valeur physique ;
- réglage PID de Ziegler-Nichols et simulation pas à pas d'un asservissement ;
- équations logiques textuelles d'un Grafcet simple (avec vérification de déterminisme) ;
- CRC16 Modbus, table de registres et conversion de registres (int16 / float32 big-endian) ;
- asservissement de vitesse moteur (réducteur, codeur, fréquence variateur) ;
- lecture simplifiée d'un schéma électrique textuel (auto-maintien, ET/OU/NON).

Toutes les unités sont explicites dans les signatures et docstrings.

Compatibilité : Python 3.12+
"""

import re
import struct
from typing import Any, Dict, List, Optional, Sequence, Tuple

__all__ = [
    "AutomatismeError",
    "capteur_4_20ma",
    "ma_de_valeur",
    "pid_ziegler_nichols",
    "pid_pas",
    "grafcet_etapes",
    "modbus_crc16",
    "crc16_vers_octets",
    "modbus_liste_registres",
    "convertir_registre",
    "valeur_vers_registres",
    "asservissement_vitesse",
    "lecture_schema",
]


class AutomatismeError(Exception):
    """Erreur de calcul d'automatisme (paramètres invalides, schéma illisible...)."""


# ---------------------------------------------------------------------------
# 1. Capteur boucle de courant 4-20 mA
# ---------------------------------------------------------------------------


def capteur_4_20ma(valeur_brute_ma: float, etendue_min: float, etendue_max: float) -> float:
    """Convertit un courant brut (mA) en valeur physique dans [etendue_min, etendue_max].

    Formule linéaire : valeur = min + (ma - 4) / 16 * (max - min).
    Lève AutomatismeError si le courant sort de la plage 4-20 mA ou si l'étendue est invalide.
    """
    if not (4.0 <= valeur_brute_ma <= 20.0):
        raise AutomatismeError(f"courant {valeur_brute_ma} mA hors plage 4-20 mA")
    if etendue_max <= etendue_min:
        raise AutomatismeError("etendue_max doit être > etendue_min")
    return etendue_min + (valeur_brute_ma - 4.0) / 16.0 * (etendue_max - etendue_min)


def ma_de_valeur(valeur: float, etendue_min: float, etendue_max: float) -> float:
    """Conversion inverse : valeur physique -> courant (mA) dans la boucle 4-20 mA.

    Formule : ma = 4 + (valeur - min) / (max - min) * 16.
    Lève AutomatismeError si la valeur sort de l'étendue.
    """
    if etendue_max <= etendue_min:
        raise AutomatismeError("etendue_max doit être > etendue_min")
    if not (etendue_min <= valeur <= etendue_max):
        raise AutomatismeError(f"valeur {valeur} hors etendue [{etendue_min}, {etendue_max}]")
    return 4.0 + (valeur - etendue_min) / (etendue_max - etendue_min) * 16.0


# ---------------------------------------------------------------------------
# 2. Régulateur PID : réglage de Ziegler-Nichols + simulation pas à pas
# ---------------------------------------------------------------------------


def pid_ziegler_nichols(ku: float, tu: float) -> Dict[str, Any]:
    """Réglage PID de Ziegler-Nichols à partir du gain ultime Ku et de la période ultime Tu (s).

    Variante boucle ouverte retenue (Tu joue le rôle du temps de retard) :
        Kp = 0,6 * Ku ;  Ti = 2 * Tu ;  Td = 0,5 * Tu
        Ki = Kp / Ti ;  Kd = Kp * Td
    Retourne {"kp", "ki", "kd", "ti", "td", "ku", "tu", "methode"}.
    Réglage indicatif (niveau 3) : à affiner sur le procédé réel.
    """
    if ku <= 0:
        raise AutomatismeError("ku (gain ultime) > 0 requis")
    if tu <= 0:
        raise AutomatismeError("tu (période ultime, s) > 0 requis")
    kp = 0.6 * ku
    ti = 2.0 * tu
    td = 0.5 * tu
    return {
        "ku": ku,
        "tu": tu,
        "kp": kp,
        "ti": ti,
        "td": td,
        "ki": kp / ti,
        "kd": kp * td,
        "methode": "Ziegler-Nichols boucle ouverte : Kp=0,6*Ku, Ti=2*Tu, Td=0,5*Tu",
    }


def pid_pas(consigne: float, mesure: float, kp: float, ki: float, kd: float,
            dt: float, t_max: float,
            modele: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
    """Simulation pas à pas (Euler, pas dt en s) d'un PID en boucle fermée.

    consigne : consigne (unité physique) ; mesure : mesure initiale (même unité).
    kp, ki, kd : gains du PID (ki en 1/s, kd en s). dt : pas de calcul (s). t_max : horizon (s).
    modele : procédé simulé, dict :
        - {"type": "premier_ordre", "gain": G, "tau": T}  : dy/dt = (G*u - y)/T  (défaut G=1, T=1)
        - {"type": "second_ordre", "gain": G, "tau1": T1, "tau2": T2} : deux maillons 1er ordre en cascade.
    La dérivée agit sur la mesure (et non sur l'erreur) pour éviter le choc de consigne.
    Retourne la liste des points {"t", "consigne", "mesure", "erreur", "commande"}.
    """
    if dt <= 0:
        raise AutomatismeError("dt (s) > 0 requis")
    if t_max <= 0:
        raise AutomatismeError("t_max (s) > 0 requis")
    modele = dict(modele or {})
    type_modele = str(modele.get("type", "premier_ordre"))
    gain = float(modele.get("gain", 1.0))
    tau = tau1 = tau2 = None
    if type_modele == "premier_ordre":
        tau = float(modele.get("tau", 1.0))
        if tau <= 0:
            raise AutomatismeError("tau (s) > 0 requis")
    elif type_modele == "second_ordre":
        tau1 = float(modele.get("tau1", 1.0))
        tau2 = float(modele.get("tau2", 1.0))
        if tau1 <= 0 or tau2 <= 0:
            raise AutomatismeError("tau1 et tau2 (s) > 0 requis")
    else:
        raise AutomatismeError(f"modele inconnu : {type_modele!r} (premier_ordre|second_ordre)")

    y = float(mesure)
    y1 = float(mesure)  # état interne du 1er maillon (2nd ordre)
    y_prev = float(mesure)
    integrale = 0.0
    points: List[Dict[str, Any]] = []
    t = 0.0
    while t <= t_max + 1e-12:
        erreur = consigne - y
        derivee = (y - y_prev) / dt
        commande = kp * erreur + ki * integrale - kd * derivee
        integrale += erreur * dt
        if type_modele == "premier_ordre":
            y = y + dt * (gain * commande - y) / tau
        else:
            y1 = y1 + dt * (gain * commande - y1) / tau1
            y = y + dt * (y1 - y) / tau2
        y_prev = y
        points.append({
            "t": round(t, 6),
            "consigne": round(consigne, 6),
            "mesure": round(y, 6),
            "erreur": round(consigne - y, 6),
            "commande": round(commande, 6),
        })
        t += dt
    return points


# ---------------------------------------------------------------------------
# 3. Grafcet simple : équations logiques + déterminisme
# ---------------------------------------------------------------------------

_COND_TOUJOURS_VRAIE = {"1", "VRAI", "TRUE", "*"}


def grafcet_etapes(etapes: Sequence[Tuple[Any, Sequence[Tuple[Any, str]]]]) -> Dict[str, Any]:
    """Équations logiques textuelles d'un Grafcet donné sous forme d'étapes.

    etapes : liste de (id_etape, transitions) où transitions = liste de (id_cible, condition).
    La condition "1" (ou VRAI/TRUE/*) est toujours vraie.
    Pour chaque étape, équation d'activation :
        X2 = (X1 ET BP1) OU (X3 ET fin)
    Une étape sans transition entrante est une étape initiale : "X1 = 1 (étape initiale)".
    Vérification de déterminisme : au plus UNE transition toujours vraie par étape
    et pas de doublon (cible, condition) — sinon "deterministe" = False avec les problèmes listés.
    """
    if not etapes:
        raise AutomatismeError("au moins une étape requise")
    ids = [str(e[0]) for e in etapes]
    if len(set(ids)) != len(ids):
        raise AutomatismeError("identifiants d'étapes en double")
    ensemble_ids = set(ids)

    entrees: Dict[str, List[Tuple[str, str]]] = {i: [] for i in ids}
    problemes: List[str] = []
    normalisees: List[Dict[str, Any]] = []
    for id_etape, transitions in etapes:
        id_etape = str(id_etape)
        vues = set()
        for trans in transitions:
            if len(trans) != 2:
                raise AutomatismeError(f"transition de {id_etape} mal formée : {trans!r} (cible, condition)")
            cible, condition = str(trans[0]), str(trans[1]).strip()
            if cible not in ensemble_ids:
                raise AutomatismeError(
                    f"transition de {id_etape} vers cible inconnue {cible!r}")
            if not condition:
                condition = "1"
            if (cible, condition) in vues:
                problemes.append(f"{id_etape} : doublon de transition ({cible}, {condition})")
            vues.add((cible, condition))
            entrees[cible].append((id_etape, condition))
            normalisees.append({"source": id_etape, "cible": cible, "condition": condition})

    # Déterminisme : une seule transition toujours vraie par étape
    for id_etape, transitions in etapes:
        id_etape = str(id_etape)
        nb_vraies = sum(
            1 for trans in transitions
            if not str(trans[1]).strip() or str(trans[1]).strip().upper() in _COND_TOUJOURS_VRAIE
        )
        if nb_vraies > 1:
            problemes.append(
                f"{id_etape} : {nb_vraies} transitions toujours vraies -> Grafcet non déterministe")

    equations: List[str] = []
    for i in ids:
        if not entrees[i]:
            equations.append(f"{i} = 1  (étape initiale)")
        else:
            termes = []
            for src, cond in entrees[i]:
                if cond.upper() in _COND_TOUJOURS_VRAIE:
                    termes.append(f"({src})")
                else:
                    termes.append(f"({src} ET {cond})")
            equations.append(f"{i} = " + " OU ".join(termes))

    return {
        "etapes": ids,
        "transitions": normalisees,
        "equations": equations,
        "deterministe": not problemes,
        "problemes": problemes,
    }


# ---------------------------------------------------------------------------
# 4. Modbus RTU : CRC16, table de registres, conversion de registres
# ---------------------------------------------------------------------------


def modbus_crc16(data: bytes) -> int:
    """CRC16 Modbus (polynôme réfléchi 0xA001, init 0xFFFF) d'une trame d'octets.

    Retourne la valeur registre (ex : trame 01 03 00 00 00 01 -> 0x0A84).
    Sur le bus RTU, les octets sont émis poids faible d'abord (84 0A) : voir crc16_vers_octets.
    """
    if not isinstance(data, (bytes, bytearray)):
        raise AutomatismeError("data doit être des octets (bytes)")
    crc = 0xFFFF
    for octet in bytes(data):
        crc ^= octet
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0xA001
            else:
                crc >>= 1
    return crc & 0xFFFF


def crc16_vers_octets(crc: int) -> bytes:
    """Octets d'émission RTU d'un CRC16 : poids faible d'abord (ex 0x0A84 -> b'\\x84\\x0A')."""
    if not (0 <= crc <= 0xFFFF):
        raise AutomatismeError("crc hors plage 0..0xFFFF")
    return bytes([crc & 0xFF, (crc >> 8) & 0xFF])


_TYPES_REGISTRE = {"int16", "uint16", "float32"}


def modbus_liste_registres(adresse_esclave: int,
                           table_correspondance: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """Construit le mapping adresse Modbus d'un esclave à partir d'une table de correspondance.

    adresse_esclave : 1..247. table_correspondance : liste de dicts
        {"registre": int (0-based), "nom": str, "type": "int16"|"uint16"|"float32",
         "gain": float (défaut 1.0), "offset": float (défaut 0.0), "unite": str (défaut "")}.
    Convention d'adressage : registres holding 4xxxx -> adresse_modbus = 40001 + registre.
    float32 occupe 2 registres consécutifs (big-endian, mot haut d'abord).
    """
    if not (1 <= int(adresse_esclave) <= 247):
        raise AutomatismeError("adresse esclave Modbus dans 1..247 requise")
    registres: List[Dict[str, Any]] = []
    vus = set()
    for entree in table_correspondance:
        reg = int(entree["registre"])
        nom = str(entree.get("nom", f"reg_{reg}"))
        type_reg = str(entree.get("type", "int16")).lower()
        if type_reg not in _TYPES_REGISTRE:
            raise AutomatismeError(f"type de registre inconnu : {type_reg!r} (int16|uint16|float32)")
        if reg < 0:
            raise AutomatismeError("registre >= 0 requis")
        nb = 2 if type_reg == "float32" else 1
        for k in range(nb):
            if reg + k in vus:
                raise AutomatismeError(f"chevauchement de registres autour de {reg}")
            vus.add(reg + k)
        registres.append({
            "registre": reg,
            "adresse_modbus": 40001 + reg,
            "nom": nom,
            "type": type_reg,
            "nb_registres": nb,
            "gain": float(entree.get("gain", 1.0)),
            "offset": float(entree.get("offset", 0.0)),
            "unite": str(entree.get("unite", "")),
        })
    registres.sort(key=lambda r: r["registre"])
    return {"adresse_esclave": int(adresse_esclave), "registres": registres}


def convertir_registre(octets: bytes, type_registre: str) -> float:
    """Convertit des octets de registre (big-endian) en valeur physique.

    type_registre : "int16" (2 octets, signé), "uint16" (2 octets), "float32" (4 octets, IEEE 754).
    """
    type_registre = type_registre.lower()
    octets = bytes(octets)
    if type_registre == "int16":
        if len(octets) != 2:
            raise AutomatismeError("int16 : 2 octets requis")
        return float(struct.unpack(">h", octets)[0])
    if type_registre == "uint16":
        if len(octets) != 2:
            raise AutomatismeError("uint16 : 2 octets requis")
        return float(struct.unpack(">H", octets)[0])
    if type_registre == "float32":
        if len(octets) != 4:
            raise AutomatismeError("float32 : 4 octets requis")
        return float(struct.unpack(">f", octets)[0])
    raise AutomatismeError(f"type de registre inconnu : {type_registre!r} (int16|uint16|float32)")


def valeur_vers_registres(valeur: float, type_registre: str) -> bytes:
    """Inverse de convertir_registre : valeur -> octets big-endian (int16/uint16/float32)."""
    type_registre = type_registre.lower()
    if type_registre == "int16":
        if not (-32768 <= valeur <= 32767):
            raise AutomatismeError("valeur hors plage int16")
        return struct.pack(">h", int(round(valeur)))
    if type_registre == "uint16":
        if not (0 <= valeur <= 65535):
            raise AutomatismeError("valeur hors plage uint16")
        return struct.pack(">H", int(round(valeur)))
    if type_registre == "float32":
        return struct.pack(">f", float(valeur))
    raise AutomatismeError(f"type de registre inconnu : {type_registre!r} (int16|uint16|float32)")


# ---------------------------------------------------------------------------
# 5. Asservissement de vitesse (moteur + réducteur + codeur + variateur)
# ---------------------------------------------------------------------------


def asservissement_vitesse(vitesse_consigne_tr_min: float, codeur_ppr: int, rapport_reducteur: float,
                           vitesse_nominale_tr_min: float = 1500.0,
                           frequence_nominale_hz: float = 50.0) -> Dict[str, Any]:
    """Grandeurs d'un asservissement de vitesse.

    vitesse_consigne_tr_min : vitesse de consigne sur l'arbre de SORTIE du réducteur (tr/min).
    codeur_ppr : impulsions par tour du codeur (monté sur l'arbre MOTEUR).
    rapport_reducteur : N_moteur / N_sortie (> 1 pour un réducteur).
    vitesse_nominale_tr_min : vitesse nominale du moteur à frequence_nominale_hz (défaut 1500 tr/min à 50 Hz).
    Retourne : tr/min moteur, fréquence de consigne du variateur (Hz, loi U/f linéaire),
    fréquence du signal codeur (Hz = tr/min moteur / 60 * ppr).
    """
    if vitesse_consigne_tr_min < 0:
        raise AutomatismeError("vitesse de consigne (tr/min) >= 0 requise")
    if codeur_ppr <= 0:
        raise AutomatismeError("codeur_ppr > 0 requis")
    if rapport_reducteur <= 0:
        raise AutomatismeError("rapport_reducteur > 0 requis")
    if vitesse_nominale_tr_min <= 0 or frequence_nominale_hz <= 0:
        raise AutomatismeError("vitesse nominale (tr/min) et fréquence nominale (Hz) > 0 requises")
    tr_min_moteur = vitesse_consigne_tr_min * rapport_reducteur
    frequence_hz = frequence_nominale_hz * tr_min_moteur / vitesse_nominale_tr_min
    codeur_hz = tr_min_moteur / 60.0 * codeur_ppr
    return {
        "vitesse_consigne_tr_min": vitesse_consigne_tr_min,
        "rapport_reducteur": rapport_reducteur,
        "tr_min_sortie": vitesse_consigne_tr_min,
        "tr_min_moteur": round(tr_min_moteur, 6),
        "frequence_variateur_hz": round(frequence_hz, 6),
        "frequence_codeur_hz": round(codeur_hz, 6),
        "codeur_ppr": int(codeur_ppr),
        "vitesse_nominale_tr_min": vitesse_nominale_tr_min,
        "frequence_nominale_hz": frequence_nominale_hz,
    }


# ---------------------------------------------------------------------------
# 6. Lecture simplifiée d'un schéma électrique textuel
# ---------------------------------------------------------------------------

_TOKEN_VALIDE = re.compile(r"^[A-Z0-9_]+$")


def _normaliser_expression(expr: str) -> str:
    """Normalise une expression logique textuelle (ET/OU/NON, parenthèses, opérandes A-Z0-9_)."""
    e = " " + expr.upper().strip() + " "
    for op in ("ET", "OU", "NON"):
        e = re.sub(rf"\s+{op}\s+", f" {op} ", e)
    e = re.sub(r"\s*([()])\s*", r" \1 ", e)
    e = re.sub(r"\s+", " ", e).strip()
    tokens = e.split(" ") if e else []
    if not tokens:
        raise AutomatismeError("expression vide")
    for tok in tokens:
        if tok in ("ET", "OU", "NON", "(", ")"):
            continue
        if not _TOKEN_VALIDE.match(tok):
            raise AutomatismeError(f"jeton invalide dans l'expression : {tok!r}")
    return e


def lecture_schema(description_textuelle: str) -> Dict[str, Any]:
    """Interprète une description textuelle simple de schéma électrique (logique à relais).

    Formes reconnues (par ligne, séparées par ';' ou retour à la ligne) :
      - "KM1 = BP1 ET S1"       -> équation explicite normalisée ;
      - "KM1 auto + BP1"        -> auto-maintien : KM1 = (KM1 ET S1) OU BP1
        (le contact d'arrêt est le 1er jeton de type S*/AU/BP0 trouvé, sinon S1 ;
         plusieurs opérandes après '+' sont reliées par OU) ;
      - "KM1 auto + BP1 - S1"   -> idem avec arrêt explicite : KM1 = (KM1 ET S1) OU BP1.
    Retourne {"lignes": [{"sortie", "equation"}], "equations": [...], "sorties": [...]}.
    """
    if not description_textuelle or not description_textuelle.strip():
        raise AutomatismeError("description vide")
    lignes = re.split(r"[;\n]", description_textuelle)
    parsees: List[Dict[str, str]] = []
    for ligne in lignes:
        ligne = ligne.strip()
        if not ligne:
            continue
        if "=" in ligne:
            sortie, expr = ligne.split("=", 1)
            sortie = sortie.strip().upper()
            if not _TOKEN_VALIDE.match(sortie):
                raise AutomatismeError(f"nom de sortie invalide : {sortie!r}")
            expr_norm = _normaliser_expression(expr)
            parsees.append({"sortie": sortie, "equation": f"{sortie} = {expr_norm}"})
            continue
        jetons = ligne.upper().split()
        if len(jetons) >= 2 and jetons[1] == "AUTO":
            sortie = jetons[0]
            if not _TOKEN_VALIDE.match(sortie):
                raise AutomatismeError(f"nom de sortie invalide : {sortie!r}")
            reste = jetons[2:]
            marches: List[str] = []
            arrets: List[str] = []
            courant = marches
            for tok in reste:
                if tok == "+":
                    courant = marches
                elif tok == "-":
                    courant = arrets
                else:
                    if not _TOKEN_VALIDE.match(tok):
                        raise AutomatismeError(f"jeton invalide : {tok!r}")
                    courant.append(tok)
            if not marches:
                raise AutomatismeError(f"{ligne!r} : au moins un bouton de marche après '+' requis")
            stop = arrets[0] if arrets else next(
                (t for t in marches if t.startswith(("S", "AU", "BP0"))), "S1")
            marches = [m for m in marches if m != stop]
            if not marches:
                raise AutomatismeError(f"{ligne!r} : bouton de marche manquant après retrait de l'arrêt")
            ou = " OU ".join(f"({m})" for m in marches)
            parsees.append({
                "sortie": sortie,
                "equation": f"{sortie} = ({sortie} ET {stop}) OU {ou}",
            })
            continue
        raise AutomatismeError(
            f"ligne non reconnue : {ligne!r} (formes : 'SORTIE = expr' ou 'SORTIE auto + BP')")
    return {
        "lignes": parsees,
        "equations": [p["equation"] for p in parsees],
        "sorties": [p["sortie"] for p in parsees],
    }
