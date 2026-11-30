# Glossaires par domaine

Corpus et termes spécifiques à chaque domaine, utilisés pour améliorer la
qualité de la traduction et de l'analyse IA.

## Domaines disponibles

| Domaine | Fichier | Commentaire |
|---|---|---|
| Technique (eau) | `technique-eau.md` | Procédés, normes |
| Juridique | `juridique.md` | Termes formels, certitudes |
| Médical | `medical.md` | Termes sensibles, confidentialité |
| Financier | `financier.md` | Termes précis, réglementaire |

## Usage

Les glossaires sont chargés par `cas_usages/traduction/code/` via
`configs/glossary.txt`. Chaque domaine doit respecter la règle de
sensibilité : si un glossaire contient des données personnelles, il ne doit
pas être synchronisé sur iCloud (ex: `00_lourd/local/glossaries/`).

## Règle de sensibilité

Documents pro/perso → soit traitement local (Argos, dans `00_lourd/local/`),
soit envoi explicite à Mistral avec clé valide ; sinon alerte et arrêt.
