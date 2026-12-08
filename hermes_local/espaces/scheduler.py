"""
Planificateur local (Hermes Local).

Jobs stockés en JSON local (Config.SCHEDULER_FILE) :
    - "rappel"    : notification à une date/heure donnée
    - "recurrent" : action répétée (horaire / quotidien / hebdomadaire)
                    actions : "rapport_journalier", "ingest_dossier", "backup", "veille",
                              "surveillance_ressources"
                    (veille : params {"cible": "all"|"sources"|<sujet_id>, "types"?,
                     "max"?, "telecharger"?, "resumer"?, "kb_collection"?} — exécutée
                     in-process via le module veille, aucun script écrit)
                    (surveillance_ressources : contrôle de saturation machine via
                     hermes_local.systeme.ressources.saturation_persistante() ;
                     notifie une seule fois par épisode quand la saturation devient
                     permanente, en proposant le modèle léger)
    - "echeances" : vérifie les échéances des tâches à venir

`run_due()` exécute les jobs arrivés à échéance et écrit les notifications
dans Config.NOTIFICATIONS_FILE (JSONL). Pensé pour être appelé par une
tâche cron système ou `cli.py scheduler run`.

Compatibilité : Python 3.12+
"""

import json
import logging
import uuid
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

from hermes_local.core.config import Config

logger = logging.getLogger(__name__)

DEFAULT_FILE = Config.SCHEDULER_FILE
DEFAULT_NOTIFICATIONS = Config.NOTIFICATIONS_FILE

ACTIONS_RECURRENTES = {"rapport_journalier", "ingest_dossier", "backup", "veille", "surveillance_ressources", "consolidation_memoire", "rescan_photos", "evaluation_qualite"}
FREQUENCES_RECURRENTES = {"horaire", "quotidien", "hebdomadaire"}
TYPES_JOB = {"rappel", "recurrent", "echeances"}


class SchedulerError(Exception):
    """Erreur de planification."""


def parse_datetime(valeur: str) -> datetime:
    """Accepte 'AAAA-MM-JJ HH:MM', 'AAAA-MM-JJ' ou ISO complet."""
    valeur = valeur.strip()
    for fmt in ("%Y-%m-%d %H:%M", "%Y-%m-%dT%H:%M", "%Y-%m-%d %H:%M:%S", "%Y-%m-%d"):
        try:
            return datetime.strptime(valeur, fmt)
        except ValueError:
            continue
    raise SchedulerError(f"Date invalide (attendu AAAA-MM-JJ HH:MM) : {valeur!r}")


class Scheduler:
    """Planificateur de jobs locaux."""

    def __init__(self, jobs_file: Optional[Path] = None,
                 notifications_file: Optional[Path] = None,
                 taches_db: Optional[Path] = None):
        self.jobs_file = Path(jobs_file or DEFAULT_FILE)
        self.jobs_file.parent.mkdir(parents=True, exist_ok=True)
        self.notifications_file = Path(notifications_file or DEFAULT_NOTIFICATIONS)
        self.notifications_file.parent.mkdir(parents=True, exist_ok=True)
        self.taches_db = Path(taches_db) if taches_db else None
        self.jobs: List[Dict[str, Any]] = []
        self._load()

    def _load(self) -> None:
        if self.jobs_file.exists():
            try:
                self.jobs = json.loads(self.jobs_file.read_text(encoding="utf-8")).get("jobs", [])
            except json.JSONDecodeError as e:
                logger.error("Jobs illisibles (%s), démarrage à vide", e)
                self.jobs = []

    def _save(self) -> None:
        self.jobs_file.write_text(
            json.dumps({"jobs": self.jobs}, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def add_rappel(self, quand: str, message: str) -> Dict[str, Any]:
        """Rappel à une date/heure : quand au format 'AAAA-MM-JJ HH:MM'."""
        dt = parse_datetime(quand)
        job = {
            "id": uuid.uuid4().hex[:8],
            "type": "rappel",
            "quand": dt.strftime("%Y-%m-%d %H:%M"),
            "message": message,
            "actif": True,
            "derniere_exec": None,
            "created_at": datetime.now().isoformat(timespec="seconds")
        }
        self.jobs.append(job)
        self._save()
        return job

    def add_recurrent(self, frequence: str, action: str,
                      params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """Job récurrent : fréquence 'horaire', 'quotidien' ou 'hebdomadaire'."""
        if frequence not in FREQUENCES_RECURRENTES:
            raise SchedulerError(f"Fréquence inconnue : {frequence}")
        if action not in ACTIONS_RECURRENTES:
            raise SchedulerError(f"Action inconnue : {action} (voir {sorted(ACTIONS_RECURRENTES)})")
        job = {
            "id": uuid.uuid4().hex[:8],
            "type": "recurrent",
            "frequence": frequence,
            "action": action,
            "params": params or {},
            "actif": True,
            "derniere_exec": None,
            "created_at": datetime.now().isoformat(timespec="seconds")
        }
        self.jobs.append(job)
        self._save()
        return job

    def add_echeances(self, horizon_heures: int = 24) -> Dict[str, Any]:
        """Job qui vérifie les échéances de tâches dans l'horizon donné."""
        job = {
            "id": uuid.uuid4().hex[:8],
            "type": "echeances",
            "horizon_heures": horizon_heures,
            "actif": True,
            "derniere_exec": None,
            "created_at": datetime.now().isoformat(timespec="seconds")
        }
        self.jobs.append(job)
        self._save()
        return job

    def list(self, inclure_inactifs: bool = True) -> List[Dict[str, Any]]:
        jobs = self.jobs if inclure_inactifs else [j for j in self.jobs if j.get("actif", True)]
        return sorted(jobs, key=lambda j: j.get("created_at", ""))

    def get(self, job_id: str) -> Optional[Dict[str, Any]]:
        for j in self.jobs:
            if j["id"] == job_id or j["id"].startswith(job_id):
                return j
        return None

    def rm(self, job_id: str) -> bool:
        job = self.get(job_id)
        if not job:
            return False
        self.jobs.remove(job)
        self._save()
        return True

    def toggle(self, job_id: str) -> Optional[Dict[str, Any]]:
        job = self.get(job_id)
        if not job:
            return None
        job["actif"] = not job.get("actif", True)
        self._save()
        return job

    def _notifier(self, titre: str, message: str) -> Dict[str, Any]:
        notif = {
            "ts": datetime.now().isoformat(timespec="seconds"),
            "titre": titre,
            "message": message
        }
        with self.notifications_file.open("a", encoding="utf-8") as f:
            f.write(json.dumps(notif, ensure_ascii=False) + "\n")
        logger.info("Notification locale : %s - %s", titre, message)
        return notif

    def _exec_recurrent(self, job: Dict[str, Any], now: datetime) -> Optional[Dict[str, Any]]:
        action = job["action"]
        params = job.get("params", {})
        if action == "evaluation_qualite":
            from hermes_local.espaces.feedback import FeedbackManager
            try:
                res = FeedbackManager().evaluer_jeu(
                    params.get("jeu") or "tests/fixtures/eval_rag.json",
                    top_k=int(params.get("top_k", 5)))
                msg = (f"P@{res['top_k']}={res['precision@k']} R@{res['top_k']}={res['rappel@k']} "
                       f"({res['questions']} questions) — historique qualite_history.jsonl")
            except Exception as e:
                logger.error("evaluation_qualite : %s", e)
                return self._notifier("Évaluation qualité", f"ERREUR : {e}")
            return self._notifier("Évaluation qualité", msg)
        if action == "rescan_photos":
            from hermes_local.espaces.photos import rescan_photos
            try:
                res = rescan_photos(params)
                msg = (f"{res['traites']} nouveau(x) fichier(s) scanné(s) "
                       f"({res['scannes']} en cache), {res['groupes']} groupe(s) de doublons")
                if res.get("plan"):
                    msg += f" — plan régénéré : {res['plan']}"
            except Exception as e:
                logger.error("rescan_photos : %s", e)
                return self._notifier("Rescan photos", f"ERREUR : {e}")
            return self._notifier("Rescan photos", msg)
        if action == "rapport_journalier":
            try:
                from examples.prive.organisateur_notes import NotesOrganizer
                rapport = NotesOrganizer().generer_rapport_journalier()
            except Exception as e:
                rapport = f"(rapport indisponible : {e})"
            return self._notifier("Rapport journalier", rapport[:500])
        if action == "ingest_dossier":
            dossier = Path(params.get("dossier") or Config.INGEST_DIR)
            if not dossier.is_dir():
                return None
            if params.get("tri_strict") and not params.get("dossier"):
                # Tri strict : le doute reste en attente dans le sas
                # tri/attente/validation/ (jamais de dossier créé ni d'indexation
                # sans validation explicite)
                from hermes_local.knowledge.tri import trier
                resultats = trier(dossier=dossier, chiffrer_sensibles=params.get("chiffrer", True))
                n = len(resultats)
                n_att = sum(1 for r in resultats if r.get("etat") != "classe")
                return self._notifier(
                    "Tri strict",
                    f"{n} fichier(s) depuis {dossier} ({n_att} en attente de validation "
                    f"dans tri/attente/validation/)")
            if not params.get("dossier"):
                # Sans dossier précis : inbox unique + tri complet (contenu, déplacement,
                # indexation KB, chiffrement des sensibles) via ingestion.ingérer()
                from hermes_local.knowledge.ingestion import ingerer
                resultats = ingerer(dossier=dossier, chiffrer_sensibles=params.get("chiffrer", True))
                n = len(resultats)
                n_sens = sum(1 for r in resultats if r.sensible)
                return self._notifier(
                    "Ingestion inbox",
                    f"{n} fichier(s) trié(s) depuis {dossier} ({n_sens} sensible(s) chiffré(s))")
            from hermes_local.knowledge.knowledge_base import KnowledgeBase
            kb = KnowledgeBase()
            n = 0
            for f in sorted(dossier.iterdir()):
                if f.is_file():
                    try:
                        kb.add_file(f)
                        n += 1
                    except Exception as e:
                        logger.warning("Ingestion %s : %s", f, e)
            return self._notifier("Ingestion dossier", f"{n} fichier(s) ingéré(s) depuis {dossier}")
        if action == "backup":
            from hermes_local.securite.backup import backup as faire_backup
            res = faire_backup(dest=params.get("dest"))
            return self._notifier("Sauvegarde", f"{res['fichiers']} fichier(s) sauvegardé(s) dans {res['dossier']}")
        if action == "veille":
            return self._exec_veille(params)
        if action == "surveillance_ressources":
            return self._exec_surveillance_ressources(job, params)
        if action == "consolidation_memoire":
            from hermes_local.espaces.memoire import MemoireManager
            res = MemoireManager().consolider(
                seuil=float(params.get("seuil", 0.9)),
                budget=params.get("budget"),
            )
            return self._notifier(
                "Consolidation memoire",
                f"{res['avant']} -> {res['apres']} entrees "
                f"({res['doublons_fusionnes']} doublon(s) fusionne(s), "
                f"{res['archivees']} archivee(s) vers la KB)")
        return None

    def _exec_surveillance_ressources(self, job: Dict[str, Any],
                                      params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Action récurrente 'surveillance_ressources' : contrôle de saturation.

        Mesure réelle (historisée), notifie une seule fois par épisode quand la
        saturation devient permanente, en proposant le modèle léger ; le drapeau
        est réarmé dès qu'un contrôle n'est plus saturé.
        """
        from hermes_local.systeme.ressources import saturation_persistante
        try:
            sat = saturation_persistante()
        except Exception as e:
            logger.warning("Surveillance ressources : %s", e)
            return None
        if not sat["sature"]:
            params["permanence_notifiee"] = False
            return None
        if sat["permanente"] and not params.get("permanence_notifiee"):
            params["permanence_notifiee"] = True
            leger = Config.MODELE_GENERATION_LEGER
            pilote_txt = ""
            if Config.AUTO_PILOTE:
                from hermes_local.systeme.ressources import basculer_modele_leger
                pilote_txt = " Auto-pilote : " + basculer_modele_leger()["message"]
            elif not params.get("pilote_deja_suggere"):
                params["pilote_deja_suggere"] = True
                pilote_txt = (" (auto-pilote désactivé — export HERMES_AUTO_PILOTE=1 "
                              "pour télécharger et basculer automatiquement)")
            return self._notifier(
                "Saturation permanente",
                f"{sat['consecutifs']} contrôles consécutifs saturés (profil léger ou "
                f"RAM libre < {Config.RAM_LIBRE_MIN_GO} Go). Passer durablement sur le "
                f"modèle léger {leger} : ollama pull {leger} si absent, puis "
                f"export HERMES_MODELE_GENERATION_LEGER={leger} (ou `chat --model auto`)."
                + pilote_txt)
        return None

    def _exec_veille(self, params: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Action récurrente 'veille' : exécute la veille in-process (module veille).

        params : {"cible": "all" | "sources" | <sujet_id>, "types"?, "max"?,
                  "telecharger"?, "resumer"?, "kb_collection"?}
        Le garde-fou local-only s'applique : aucun appel réseau si HERMES_LOCAL_ONLY=1.
        """
        from hermes_local.espaces.veille import Veille
        v = Veille()
        cible = params.get("cible", "all")
        types = params.get("types") or None
        max_par_type = int(params.get("max", 5))
        telecharger = bool(params.get("telecharger", False))
        resumer = bool(params.get("resumer", False))
        kb_collection = params.get("kb_collection") or None
        try:
            if cible == "sources":
                recaps = v.executer_sources(max_items=max_par_type, resumer=resumer,
                                            kb_collection=kb_collection)
                n_nouv = sum(r["nouveaux"] for r in recaps)
                return self._notifier(
                    "Veille (sources)",
                    f"{len(recaps)} source(s) lue(s), {n_nouv} nouvel(s) item(s)")
            ids = [s["id"] for s in v.list_sujets()] if cible == "all" else [cible]
            total, erreurs = 0, []
            for sid in ids:
                try:
                    recap = v.executer_sujet(sid, types=types, max_par_type=max_par_type,
                                             telecharger=telecharger, resumer=resumer,
                                             kb_collection=kb_collection)
                    total += recap["nouveaux"]
                except ValueError as e:
                    erreurs.append(str(e))
            msg = f"{len(ids)} sujet(s), {total} nouveau(x) résultat(s)"
            if erreurs:
                msg += " — " + "; ".join(erreurs)
            return self._notifier("Veille (sujets)", msg)
        except ValueError as e:
            return self._notifier("Veille refusée", str(e))

    def _exec_echeances(self, job: Dict[str, Any], now: datetime) -> List[Dict[str, Any]]:
        from hermes_local.espaces.taches import TaskManager
        tm = TaskManager(db_path=self.taches_db)
        horizon = now + timedelta(hours=int(job.get("horizon_heures", 24)))
        notifs = []
        for t in tm.list(statut="a_faire") + tm.list(statut="en_cours"):
            if t.echeance:
                try:
                    ech = parse_datetime(t.echeance)
                except SchedulerError:
                    continue
                if now <= ech <= horizon:
                    notifs.append(self._notifier(
                        "Échéance proche", f"[{t.id}] {t.titre} — échéance {t.echeance}"))
        return notifs

    def run_due(self, now: Optional[datetime] = None) -> List[Dict[str, Any]]:
        """Exécute les jobs arrivés à échéance. Retourne les notifications produites."""
        now = now or datetime.now()
        notifs: List[Dict[str, Any]] = []
        for job in self.jobs:
            if not job.get("actif", True):
                continue
            if job["type"] == "rappel":
                quand = parse_datetime(job["quand"])
                if now >= quand and job.get("derniere_exec") != job["quand"]:
                    notifs.append(self._notifier("Rappel", job["message"]))
                    job["derniere_exec"] = job["quand"]
            elif job["type"] == "recurrent":
                derniere = job.get("derniere_exec")
                dernier = datetime.fromisoformat(derniere) if derniere else None
                du = False
                if dernier is None:
                    du = True
                elif job["frequence"] == "horaire" and (now - dernier) >= timedelta(hours=1):
                    du = True
                elif job["frequence"] == "quotidien" and dernier.date() < now.date():
                    du = True
                elif job["frequence"] == "hebdomadaire" and (now - dernier).days >= 7:
                    du = True
                if du:
                    res = self._exec_recurrent(job, now)
                    if res:
                        notifs.append(res)
                    job["derniere_exec"] = now.isoformat(timespec="seconds")
            elif job["type"] == "echeances":
                notifs.extend(self._exec_echeances(job, now))
                job["derniere_exec"] = now.isoformat(timespec="seconds")
        self._save()
        return notifs

    def notifications(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Lit les dernières notifications produites."""
        if not self.notifications_file.exists():
            return []
        lignes = self.notifications_file.read_text(encoding="utf-8").strip().splitlines()
        out = []
        for ligne in lignes[-limit:]:
            try:
                out.append(json.loads(ligne))
            except json.JSONDecodeError:
                continue
        return out
