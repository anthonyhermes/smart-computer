# Archive — JSON parsés avant nettoyage des titres parasites

**Date** : 2026-11-10
**Source** : `C:/ia_runtime/00_lourd/kb/parsed_json_avant_nettoyage/`
**Destination** : `C:/ia_runtime/00_lourd/10_archive/kb_parsed_json_avant_nettoyage_20261110/`

## Contenu

72 fichiers JSON (253 Mo) — état des `parsed_json/` **avant** les deux passes de nettoyage
des titres parasites.

## Pourquoi cet archivage

Certains PDF techniques produisaient des « titres » qui étaient en réalité du bruit
d'extraction : équations mal détectées (`∗ ∫ ( ) 1 0 (9-26)`), lettres isolées (`A`, `W`,
`C`, `S`, `T`, `M`), symboles mathématiques (`∑`). Ces titres polluaient l'embedding et
saturaient la recherche : les chunks d'une même section se ressemblaient tous et
remontaient en bloc, écrasant les résultats pertinents.

Deux passes ont été appliquées via `kb_clean_chunks.py` :

1. **Passe 1** — retrait du préfixe `[Section: ...]` quand le titre racine est du bruit
   → 34 122 chunks nettoyés (22,3 %), 64 fichiers
2. **Passe 2** (`--corps`) — retrait des lignes de bruit en tête du corps du chunk
   → 6 052 chunks nettoyés (4,0 %), 67 fichiers

Résultat mesuré : le bruit en première ligne de chunk est passé de **4,5 % à 0,56 %**.

## Vérification d'intégrité

Chaque fichier a été copié puis vérifié par SHA-256 avant suppression de la source.
72/72 fichiers vérifiés, 0 erreur.

## Restauration

Pour revenir à l'état d'avant nettoyage :

```bash
cd C:/ia_runtime/00_lourd
cp 10_archive/kb_parsed_json_avant_nettoyage_20261110/*.json kb/parsed_json/
python C:/Users/antho/iCloudDrive/ia/kb_rebuild_index.py
```

⚠️ Le rebuild prend ~2h30. Ne restaurer que si le nettoyage a cassé quelque chose.

## Contexte

Le nettoyage a corrigé un défaut de recherche observé : la requête
« kemira coagulation floculation » ne remontait pas le kemira (distance 1,437, hors
du top 50). Après nettoyage et rebuild : kemira p.229 en premier résultat, distance 0,525.
