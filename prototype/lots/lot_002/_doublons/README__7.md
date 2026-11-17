# Suivi des travaux — appartements

Ce dossier ne stocke pas de données : il documente **où** vivent les données de
suivi des travaux et **comment** les consulter. Le registre lui-même est dans
`finance.db` (hors iCloud), pour éviter de dupliquer une source de vérité.

## Où sont les données

| Élément | Emplacement |
|---|---|
| Registre des dépenses | `C:/ia_runtime/00_lourd/finance/finance.db`, table `transactions` |
| Factures et devis (PDF) | `C:/ia_runtime/00_lourd/finance/input/travaux_appartement_locatif/` |
| Relevés bancaires source | `C:/ia_runtime/00_lourd/finance/input/wise_2017_2026/` |

## Chantiers suivis

Les travaux sont ventilés par catégorie dans `transactions.category` :

| Catégorie | Chantier | Période |
|---|---|---|
| `Travaux - Residence secondaire St Jacques des Arrets` | Résidence secondaire | jusqu'au 2026-09-19 |
| `Travaux - Investissement locatif Oullins` | Appartement en investissement locatif | depuis 2026-09-20 |

La césure au 20 septembre 2026 est une décision explicite : avant, les achats
Leroy Merlin concernent St Jacques des Arrêts ; après, Oullins.

## Consulter le registre

```bash
# total par chantier
./07_tools/ia.sh -c "
import sqlite3
c = sqlite3.connect('C:/ia_runtime/00_lourd/finance/finance.db')
for r in c.execute(\"select category, count(*), round(sum(amount),2) from transactions where category like 'Travaux%' group by 1\"):
    print(r)
"
```

## Règles

1. **Une seule source de vérité** : `finance.db`. Ne pas recopier les montants
   dans un fichier de ce dossier — ils divergeraient au premier ajout.
2. **Facture = une ligne** dans `transactions`, avec la référence du document
   dans `notes` (`Source: <nom du fichier>.pdf | <détail>`).
3. **Les PDF sont archivés avec un nom daté** :
   `YYYY-MM-DD - <fournisseur> - Facture <référence> - <montant> EUR TTC.pdf`,
   copiés puis vérifiés par SHA-256 (jamais déplacés depuis iCloud).
4. **Les montants en devise étrangère ne sont pas additionnés** aux montants en
   euros sans conversion explicite : la colonne `amount` garde la devise
   d'origine, le libellé porte la devise entre parenthèses.

## État au 2026-11-11

| Chantier | Lignes | Montant |
|---|---|---|
| Résidence secondaire St Jacques des Arrêts | 15 | 3 254,07 EUR |
| Investissement locatif Oullins | 27 | 8 172,27 EUR |
| **Total** | **42** | **11 426,34 EUR** |

Dont deux factures d'électricité (123elec 1 033,37 EUR et ELEC44 351,88 EUR)
intégrées le 2026-11-09 dans le chantier Oullins.
