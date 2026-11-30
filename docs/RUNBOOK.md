# Runbook — pannes courantes (D148)

Toutes les commandes sont en **lecture seule** ou limitées au projet ; aucune
modification système, aucun kill de processus, aucune désinstallation.

## Disque C: < 5 % libre
1. `python scripts/health_check.py` → confirme l'alerte.
2. Lister les gros dossiers (lecture seule) :
   `powershell "Get-ChildItem C:\ -Directory | ForEach-Object { \$s=(Get-ChildItem \$_.FullName -Recurse -File -ErrorAction SilentlyContinue | Measure-Object -Property Length -Sum).Sum; [pscustomobject]@{Dossier=\$_.FullName; Go=[math]::Round(\$s/1GB,1)} } | Sort-Object Go -Descending | Select-Object -First 20"`
3. `photo-tri` : lancer `verify_doublons.py` (dry-run) pour voir le gisement de doublons,
   puis `rapport_doublons_vignettes.py` avant toute décision.
4. `kb rm --older-than AAAA-MM-JJ --dry-run` pour compter (jamais sans --dry-run/--confirmer).
5. `kb backup` avant toute purge définitive.

## RAM libre < 1 Go
1. `python scripts/health_check.py` → alerte RAM.
2. `hermes status` → top processus (lecture seule).
3. Fermer les applications lourdes **manuellement** (le projet ne tue jamais de processus).
4. Relancer `hermes tri traiter --max 50` par petits lots (garde-fou RAM intégré).

## Ollama ne répond pas
1. `hermes status` → `ollama_up: false`.
2. Le watchdog (`prototype/watchdog.ps1`) tente une relance ; sinon démarrer Ollama manuellement.
3. Mode dégradé : `kb ask --sans-rag` répond sans RAG ; le cache IA (`ia_cache.db`) couvre les réponses fréquentes.
4. `python scripts/doctor.py` pour le diagnostic complet.

## Post-incident (D149)
- Noter la date/heure, la métrique en alerte, la cause probable, l'action prise.
- Ajouter une ligne dans `optimisations_pc.md` (section incident).
- Si une piste du backlog aurait évité l'incident, la monter en priorité.
