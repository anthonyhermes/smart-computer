# Automatisme (lot 9, chantier C24)

Calculs déterministes d'automatisme industriel, **100 % local** (stdlib uniquement,
aucun appel LLM). Module : `hermes_local/espaces/automatisme.py`, CLI :
`hermes_local/cli_automatisme.py` (câblée dans `cli.py` à l'intégration via `register(sub)`),
skills : `hermes_local/espaces/automatisme_skills.py` (`SKILLS_AUTOMATISME`).

## Fonctions (`hermes_local.espaces.automatisme`)

| Fonction | Rôle |
|---|---|
| `capteur_4_20ma(ma, min, max)` / `ma_de_valeur(v, min, max)` | Conversion linéaire boucle 4-20 mA ↔ valeur physique |
| `pid_ziegler_nichols(ku, tu)` | Réglage PID (boucle ouverte) : Kp=0,6·Ku, Ti=2·Tu, Td=0,5·Tu, Ki=Kp/Ti, Kd=Kp·Td |
| `pid_pas(consigne, mesure, kp, ki, kd, dt, t_max, modele)` | Simulation pas à pas (Euler) d'un PID ; procédé 1er ordre (`gain`, `tau`) ou 2nd ordre (`tau1`, `tau2`) ; dérivée sur la mesure |
| `grafcet_etapes(etapes)` | Équations logiques textuelles + vérification de déterminisme (une seule transition toujours vraie par étape) |
| `modbus_crc16(data)` / `crc16_vers_octets(crc)` | CRC16 Modbus (0xA001, init 0xFFFF) ; octets d'émission RTU poids faible d'abord |
| `modbus_liste_registres(adresse, table)` | Mapping 4xxxx d'une table de correspondance (`int16`/`uint16`/`float32`) |
| `convertir_registre(octets, type)` / `valeur_vers_registres(v, type)` | Registres big-endian : int16 (2 o), uint16 (2 o), float32 IEEE 754 (4 o) |
| `asservissement_vitesse(consigne_tr_min, ppr, rapport, n_nom=1500, f_nom=50)` | tr/min moteur = consigne × rapport ; fréquence variateur (loi U/f) ; fréquence codeur (Hz) |
| `lecture_schema(texte)` | Schéma à relais textuel : `KM1 = BP1 ET S1` ou auto-maintien `KM1 auto + BP1` → `KM1 = (KM1 ET S1) OU (BP1)` |

## CLI

```bash
hermes automatisme capteur --ma 12 --min 0 --max 100 --json     # -> 50.0
hermes automatisme capteur --inverse --valeur 50 --min 0 --max 100   # -> 12 mA
hermes automatisme pid regler --ku 10 --tu 20 --json            # Kp=6, Ti=40, Td=10
hermes automatisme pid simuler --consigne 10 --kp 6 --ki 0.15 --kd 60 \
    --dt 0.005 --t-max 200 --modele premier_ordre --gain 1 --tau 1 --json
hermes automatisme grafcet --etape X1 --etape X2 \
    --transition "X1>X2:BP1" --transition "X2>X1:fin" --json
hermes automatisme modbus-crc --trame "01 03 00 00 00 01" --json  # CRC 0x0A84
hermes automatisme modbus-convert --type float32 --octets "42 48 00 00"   # -> 50.0
hermes automatisme modbus-registres --adresse 1 \
    --table "0=temperature:float32;2=pression:int16" --json
hermes automatisme variateur --consigne 100 --ppr 1024 --rapport 10 --json
hermes automatisme schema --description "KM1 auto + BP1" --json
```

Toutes les sous-commandes acceptent `--json`.

## Skills (`SKILLS_AUTOMATISME`)

Niveaux de confiance : **1-2** pour les conversions exactes (capteur 4-20 mA, CRC16,
registres, table Modbus, variateur, Grafcet, schéma) ; **3** pour le PID (réglage
Ziegler-Nichols et simulation : indicatif, à affiner sur le procédé réel).

## Limites

- **Grafcet simple** : équations d'activation textuelles uniquement ; pas de
  temporisations, compteurs, actions associées ni simulation d'exécution ; le
  déterminisme est vérifié structurellement (transitions toujours vraies, doublons),
  pas par évaluation sur un scénario de capteurs.
- **Modbus RTU basique** : CRC16, adressage 4xxxx et conversions de registres
  big-endian uniquement ; pas de trames complètes émises/parsées (pas de gestion
  d'erreurs de communication, de registres d'entrée 3xxxx, ni de endianness
  « word-swapped » des automates).
- **PID** : réglage Ziegler-Nichols indicatif (variante boucle ouverte retenue :
  Kp=0,6·Ku, Ti=2·Tu, Td=0,5·Tu) et simulation Euler à pas fixe sur procédés
  1er/2nd ordre simplifiés — pas un modèle de procédé industriel complet.
- **Variateur** : loi U/f linéaire supposée, codeur supposé sur l'arbre moteur.
- **Schéma** : mini-langage textuel (ET/OU/NON, parenthèses, auto-maintien) ; pas un
  parseur de schéma graphique.
