"""
Module d'intégration avec Hermes (NOUS)

Ce module permet d'utiliser Hermes comme interface utilisateur tout en 
exécutant le travail récurrent en local, avec escalade vers l'API si nécessaire.

Architecture :
- Hermes sert d'interface conversationnelle
- Les tâches sont exécutées localement via ia_local.py
- Si le local échoue, escalade automatique vers l'API
- Résultats mis en cache pour éviter les calculs répétitifs

Utilisation :
1. Configurer les variables d'environnement (MISTRAL_API_KEY, etc.)
2. Importer ce module dans vos scripts
3. Utiliser les fonctions wrap_* pour envelopper vos tâches

Compatibilité : Python 3.12+
"""

import json
import logging
from typing import Optional, Dict, Any, Callable, List, Tuple
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path

from hermes_local.core.ia_local import ia_manager, IAConfig

# Configuration du logging
logger = logging.getLogger(__name__)


class TaskType(Enum):
    """Types de tâches supportées"""
    GENERATION = "generation"
    TRADUCTION = "translation"
    EMBEDDING = "embedding"
    CHAT = "chat"
    CUSTOM = "custom"


class TaskPriority(Enum):
    """Niveaux de priorité pour les tâches"""
    LOW = "low"      # Peut attendre, exécution en arrière-plan
    NORMAL = "normal"  # Exécution normale
    HIGH = "high"    # Exécution immédiate
    CRITICAL = "critical"  # Doit réussir, escalade agressive


@dataclass
class TaskResult:
    """Résultat d'une tâche exécutée"""
    success: bool
    result: Any = None
    source: str = "unknown"  # 'local', 'api', 'cache', 'failed'
    error: Optional[str] = None
    execution_time: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "success": self.success,
            "result": self.result,
            "source": self.source,
            "error": self.error,
            "execution_time": self.execution_time,
            "metadata": self.metadata
        }


@dataclass
class TaskConfig:
    """Configuration d'une tâche"""
    task_type: TaskType
    priority: TaskPriority = TaskPriority.NORMAL
    max_retries: int = 3
    timeout: float = 300.0  # 5 minutes par défaut
    use_cache: bool = True
    fallback_to_api: bool = False  # OPT-IN : jamais d'envoi API externe par défaut
    model: Optional[str] = None
    temperature: float = 0.7
    max_tokens: int = 2048
    
    # Pour la traduction
    from_lang: Optional[str] = None
    to_lang: Optional[str] = None
    
    # Métadonnées
    name: str = "unnamed_task"
    description: str = ""
    tags: List[str] = field(default_factory=list)


class HermesLocalBridge:
    """
    Pont entre Hermes et l'exécution locale
    
    Ce module permet de :
    1. Recevoir des requêtes depuis Hermes
    2. Les exécuter localement avec fallback
    3. Retourner les résultats à Hermes
    4. Gérer la mise en cache et le suivi
    """
    
    def __init__(self):
        self.ia_manager = ia_manager
        self.task_history: List[TaskResult] = []
        self._initialize()
    
    def _initialize(self):
        """Initialisation du bridge"""
        logger.info("Initialisation du bridge Hermes-Local")
        status = self.ia_manager.get_status()
        logger.info(f"Statut des services : {json.dumps(status, indent=2, ensure_ascii=False)}")
    
    def execute_task(self, config: TaskConfig, **kwargs) -> TaskResult:
        """
        Exécute une tâche avec gestion automatique du fallback
        
        Args:
            config: Configuration de la tâche
            **kwargs: Arguments supplémentaires spécifiques à la tâche
            
        Returns:
            TaskResult avec le résultat et les métadonnées
        """
        import time
        start_time = time.time()
        
        result = TaskResult(
            success=False,
            source="pending",
            error=None,
            metadata={"config": config.to_dict() if hasattr(config, 'to_dict') else str(config)}
        )
        
        try:
            # Exécuter selon le type de tâche
            if config.task_type == TaskType.CHAT:
                response, source = self.ia_manager.chat(
                    kwargs.get('messages', []),
                    model=config.model,
                    temperature=config.temperature,
                    max_tokens=config.max_tokens,
                    use_cache=config.use_cache
                )
                result.result = response
                result.source = source
                result.success = response is not None
                
            elif config.task_type == TaskType.GENERATION:
                response, source = self.ia_manager.generate(
                    kwargs.get('prompt', ''),
                    system=kwargs.get('system'),
                    model=config.model,
                    temperature=config.temperature,
                    max_tokens=config.max_tokens,
                    use_cache=config.use_cache
                )
                result.result = response
                result.source = source
                result.success = response is not None
                
            elif config.task_type == TaskType.TRADUCTION:
                text = kwargs.get('text', '')
                response, source = self.ia_manager.translate(
                    text,
                    config.from_lang or 'auto',
                    config.to_lang or 'fr',
                    use_cache=config.use_cache
                )
                result.result = response
                result.source = source
                result.success = response is not None
                
            elif config.task_type == TaskType.EMBEDDING:
                text = kwargs.get('text', '')
                response, source = self.ia_manager.embeddings(
                    text,
                    model=config.model,
                    use_cache=config.use_cache
                )
                result.result = response
                result.source = source
                result.success = response is not None
                
            elif config.task_type == TaskType.CUSTOM:
                # Exécuter une fonction custom
                func = kwargs.get('func')
                if func and callable(func):
                    call_args = kwargs.get('args', {}) or {}
                    result.result = func(*call_args.get('args', ()), **call_args.get('kwargs', {}))
                    result.source = "custom"
                    result.success = True
                else:
                    result.error = "Aucune fonction custom fournie"
                    
            else:
                result.error = f"Type de tâche non supporté : {config.task_type}"
            
            # Gestion du fallback si échec et autorisé
            if not result.success and config.fallback_to_api:
                logger.warning(f"Échec initial, tentative de fallback pour {config.name}")
                result = self._attempt_fallback(config, result, **kwargs)
            
        except Exception as e:
            result.error = str(e)
            logger.error(f"Erreur lors de l'exécution de {config.name} : {e}")
        
        result.execution_time = time.time() - start_time
        
        # Ajouter à l'historique
        self.task_history.append(result)
        
        # Limiter l'historique à 1000 tâches
        if len(self.task_history) > 1000:
            self.task_history = self.task_history[-1000:]
        
        return result
    
    def _attempt_fallback(self, config: TaskConfig, initial_result: TaskResult, **kwargs) -> TaskResult:
        """
        Tentative de fallback vers l'API si le local a échoué
        
        Args:
            config: Configuration de la tâche
            initial_result: Résultat initial échoué
            **kwargs: Arguments de la tâche
            
        Returns:
            TaskResult mis à jour
        """
        # Pour l'instant, le fallback est géré automatiquement par ia_manager
        # Cette méthode peut être étendue pour des stratégies de fallback plus complexes
        
        if config.task_type == TaskType.TRADUCTION:
            # Réessayer avec l'API explicitement (opt-in requis des deux côtés)
            text = kwargs.get('text', '')
            if IAConfig.ALLOW_API_FALLBACK and IAConfig.API_MISTRAL_KEY:
                response, source = self.ia_manager.translate(
                    text,
                    config.from_lang or 'auto',
                    config.to_lang or 'fr',
                    use_cache=False  # On a déjà essayé le cache
                )
                if response:
                    initial_result.result = response
                    initial_result.source = source
                    initial_result.success = True
                    initial_result.error = None
        
        return initial_result
    
    def batch_execute(self, configs: List[TaskConfig], **kwargs) -> List[TaskResult]:
        """
        Exécute plusieurs tâches en batch
        
        Args:
            configs: Liste de configurations de tâches
            **kwargs: Arguments communs à toutes les tâches
            
        Returns:
            Liste de TaskResult
        """
        results = []
        
        for config in configs:
            # Fusionner les kwargs avec les args spécifiques
            task_kwargs = kwargs.copy()
            
            if config.task_type == TaskType.CHAT:
                task_kwargs['messages'] = task_kwargs.get('messages', [])
            elif config.task_type == TaskType.GENERATION:
                task_kwargs['prompt'] = task_kwargs.get('prompt', '')
            elif config.task_type == TaskType.TRADUCTION:
                task_kwargs['text'] = task_kwargs.get('text', '')
            elif config.task_type == TaskType.EMBEDDING:
                task_kwargs['text'] = task_kwargs.get('text', '')
            
            result = self.execute_task(config, **task_kwargs)
            results.append(result)
            
            # Log progress
            status = "✓" if result.success else "✗"
            logger.info(f"{status} Tâche {config.name} : {result.source} ({result.execution_time:.2f}s)")
        
        return results
    
    def get_status(self) -> Dict[str, Any]:
        """Retourne l'état complet du système"""
        return {
            "services": self.ia_manager.get_status(),
            "tasks_completed": len([t for t in self.task_history if t.success]),
            "tasks_failed": len([t for t in self.task_history if not t.success]),
            "total_tasks": len(self.task_history)
        }
    
    def clear_cache(self):
        """Efface le cache"""
        import os
        if self.ia_manager.cache.db_path.exists():
            os.remove(self.ia_manager.cache.db_path)
            logger.info("Cache effacé")
        return True


# Instance globale
bridge = HermesLocalBridge()


# Fonctions utilitaires pour une intégration facile avec Hermes

def hermes_chat(messages: List[Dict[str, str]], **kwargs) -> Dict[str, Any]:
    """
    Fonction à appeler depuis Hermes pour une requête chat
    
    Args:
        messages: Liste de messages au format Hermes
        **kwargs: Options supplémentaires (model, temperature, etc.)
        
    Returns:
        Dict avec le résultat et les métadonnées
    """
    config = TaskConfig(
        task_type=TaskType.CHAT,
        name="hermes_chat",
        priority=TaskPriority.NORMAL,
        model=kwargs.get('model'),
        temperature=kwargs.get('temperature', 0.7),
        max_tokens=kwargs.get('max_tokens', 2048),
        use_cache=kwargs.get('use_cache', True),
        fallback_to_api=kwargs.get('fallback_to_api', False)
    )
    
    result = bridge.execute_task(config, messages=messages)
    return result.to_dict()


def hermes_generate(prompt: str, **kwargs) -> Dict[str, Any]:
    """
    Fonction à appeler depuis Hermes pour de la génération
    
    Args:
        prompt: Prompt utilisateur
        **kwargs: Options supplémentaires
        
    Returns:
        Dict avec le résultat
    """
    config = TaskConfig(
        task_type=TaskType.GENERATION,
        name="hermes_generate",
        priority=TaskPriority.NORMAL,
        model=kwargs.get('model'),
        temperature=kwargs.get('temperature', 0.7),
        max_tokens=kwargs.get('max_tokens', 2048),
        use_cache=kwargs.get('use_cache', True),
        fallback_to_api=kwargs.get('fallback_to_api', False)
    )
    
    result = bridge.execute_task(config, prompt=prompt, system=kwargs.get('system'))
    return result.to_dict()


def hermes_translate(text: str, from_lang: str = 'auto', to_lang: str = 'fr', **kwargs) -> Dict[str, Any]:
    """
    Fonction à appeler depuis Hermes pour de la traduction
    
    Args:
        text: Texte à traduire
        from_lang: Langue source
        to_lang: Langue cible
        **kwargs: Options supplémentaires
        
    Returns:
        Dict avec le résultat
    """
    config = TaskConfig(
        task_type=TaskType.TRADUCTION,
        name="hermes_translate",
        priority=TaskPriority.NORMAL,
        from_lang=from_lang,
        to_lang=to_lang,
        use_cache=kwargs.get('use_cache', True),
        fallback_to_api=kwargs.get('fallback_to_api', False)
    )
    
    result = bridge.execute_task(config, text=text)
    return result.to_dict()


def hermes_embeddings(text: str, **kwargs) -> Dict[str, Any]:
    """
    Fonction à appeler depuis Hermes pour des embeddings
    
    Args:
        text: Texte à embedder
        **kwargs: Options supplémentaires
        
    Returns:
        Dict avec le résultat
    """
    config = TaskConfig(
        task_type=TaskType.EMBEDDING,
        name="hermes_embeddings",
        priority=TaskPriority.NORMAL,
        model=kwargs.get('model', 'bge-m3'),
        use_cache=kwargs.get('use_cache', True),
        fallback_to_api=kwargs.get('fallback_to_api', False)
    )
    
    result = bridge.execute_task(config, text=text)
    return result.to_dict()


def hermes_custom(func: Callable, **kwargs) -> Dict[str, Any]:
    """
    Fonction à appeler depuis Hermes pour une tâche custom
    
    Args:
        func: Fonction à exécuter
        **kwargs: Arguments pour la fonction
        
    Returns:
        Dict avec le résultat
    """
    config = TaskConfig(
        task_type=TaskType.CUSTOM,
        name=kwargs.get('name', 'custom_task'),
        priority=TaskPriority.NORMAL,
        use_cache=kwargs.get('use_cache', False),
        fallback_to_api=kwargs.get('fallback_to_api', False)
    )
    
    result = bridge.execute_task(config, func=func, args=kwargs.get('args', {}))
    return result.to_dict()


# Décorateur pour envelopper des fonctions existantes

def hermes_task(task_type: TaskType = TaskType.CUSTOM, **default_kwargs):
    """
    Décorateur pour transformer une fonction en tâche Hermes
    
    Exemple :
        @hermes_task(TaskType.GENERATION, temperature=0.9)
        def generate_poem(topic: str) -> str:
            return ia_manager.generate(f"Écris un poème sur {topic}")
    """
    def decorator(func: Callable):
        def wrapper(*args, **kwargs):
            # Fusionner les kwargs
            all_kwargs = default_kwargs.copy()
            all_kwargs.update(kwargs)
            
            config = TaskConfig(
                task_type=task_type,
                name=func.__name__,
                priority=TaskPriority.NORMAL,
                **{k: v for k, v in all_kwargs.items() 
                   if k in ['model', 'temperature', 'max_tokens', 'use_cache', 'fallback_to_api']}
            )
            
            result = bridge.execute_task(config, func=func, args={'args': args, 'kwargs': kwargs})
            return result
        
        return wrapper
    return decorator


# Classe pour gérer les workflows complexes
class HermesWorkflow:
    """
    Gestionnaire de workflows complexes avec plusieurs étapes
    
    Permet de définir des enchaînements de tâches avec dépendances
    et gestion automatique du fallback.
    """
    
    def __init__(self, name: str = "unnamed_workflow"):
        self.name = name
        self.steps: List[Dict[str, Any]] = []
        self.bridge = bridge
    
    @staticmethod
    def _substitute(value, mapping: Dict[str, Any]):
        """Remplace les placeholders {cle} dans les chaînes (récursif, sûr)"""
        if isinstance(value, str):
            for key, val in mapping.items():
                if val is not None:
                    value = value.replace("{" + str(key) + "}", str(val))
            return value
        if isinstance(value, dict):
            return {k: HermesWorkflow._substitute(v, mapping) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [HermesWorkflow._substitute(v, mapping) for v in value]
        return value
    
    def add_step(self, task_config: TaskConfig, **kwargs):
        """Ajoute une étape au workflow"""
        self.steps.append({
            'config': task_config,
            'kwargs': kwargs
        })
        return self
    
    def execute(self, **global_kwargs) -> List[TaskResult]:
        """Exécute le workflow complet"""
        results = []
        
        for i, step in enumerate(self.steps):
            config = step['config']
            fmt = dict(global_kwargs)
            for j, r in enumerate(results):
                fmt[f'step_{j}_result'] = r.result
            if results:
                fmt['last_result'] = results[-1].result
            step_kwargs = {**global_kwargs, **step['kwargs']}
            step_kwargs = {k: self._substitute(v, fmt) for k, v in step_kwargs.items()}
            
            logger.info(f"Étape {i+1}/{len(self.steps)} : {config.name}")
            
            result = self.bridge.execute_task(config, **step_kwargs)
            results.append(result)
            
            # Si une étape critique échoue, on s'arrête
            if not result.success and config.priority == TaskPriority.CRITICAL:
                logger.error(f"Échec de l'étape critique {config.name}, arrêt du workflow")
                break
        
        return results
    
    def execute_with_context(self, context: Dict[str, Any] = None, **global_kwargs) -> Dict[str, Any]:
        """
        Exécute le workflow avec un contexte partagé entre les étapes
        
        Le contexte est passé à chaque étape et peut être modifié
        """
        context = context or {}
        results = []
        
        for i, step in enumerate(self.steps):
            config = step['config']
            fmt = {**global_kwargs, **context}
            if results:
                fmt['last_result'] = results[-1].result
            step_kwargs = {**global_kwargs, **step['kwargs'], **context}
            step_kwargs = {k: self._substitute(v, fmt) for k, v in step_kwargs.items()}
            
            logger.info(f"Étape {i+1}/{len(self.steps)} : {config.name}")
            
            result = self.bridge.execute_task(config, **step_kwargs)
            results.append(result)
            
            # Mettre à jour le contexte avec le résultat
            context[f'step_{i}_result'] = result.result
            context[f'step_{i}_success'] = result.success
            context[f'step_{i}_source'] = result.source
            
            # Si une étape critique échoue, on s'arrête
            if not result.success and config.priority == TaskPriority.CRITICAL:
                logger.error(f"Échec de l'étape critique {config.name}, arrêt du workflow")
                break
        
        return {
            'results': results,
            'context': context,
            'all_success': all(r.success for r in results)
        }


# Exemple de workflow pour l'espace professionnel
def create_pro_workflow() -> HermesWorkflow:
    """Crée un workflow type pour l'espace professionnel"""
    workflow = HermesWorkflow("espace_pro")
    
    # Étape 1 : Résumer un document
    workflow.add_step(
        TaskConfig(
            task_type=TaskType.GENERATION,
            name="resume_document",
            priority=TaskPriority.HIGH,
            temperature=0.3,
            max_tokens=1024
        ),
        prompt="Résumé ce document en 5 points clés : {document}"
    )
    
    # Étape 2 : Traduire le résumé
    workflow.add_step(
        TaskConfig(
            task_type=TaskType.TRADUCTION,
            name="translate_summary",
            priority=TaskPriority.NORMAL,
            from_lang='fr',
            to_lang='en'
        ),
        text="{resume}"  # Sera remplacé par le résultat de l'étape 1
    )
    
    # Étape 3 : Générer des tags
    workflow.add_step(
        TaskConfig(
            task_type=TaskType.GENERATION,
            name="generate_tags",
            priority=TaskPriority.LOW,
            temperature=0.9
        ),
        prompt="Génère 5 tags pertinents pour ce document : {document}"
    )
    
    return workflow


# Exemple de workflow pour l'espace privé
def create_perso_workflow() -> HermesWorkflow:
    """Crée un workflow type pour l'espace privé"""
    workflow = HermesWorkflow("espace_prive")
    
    # Étape 1 : Organiser des notes
    workflow.add_step(
        TaskConfig(
            task_type=TaskType.GENERATION,
            name="organize_notes",
            priority=TaskPriority.NORMAL,
            temperature=0.5
        ),
        prompt="Organise ces notes en catégories : {notes}"
    )
    
    # Étape 2 : Générer un plan d'action
    workflow.add_step(
        TaskConfig(
            task_type=TaskType.GENERATION,
            name="action_plan",
            priority=TaskPriority.HIGH,
            temperature=0.7
        ),
        prompt="Crée un plan d'action basé sur ces notes organisées : {organized_notes}"
    )
    
    return workflow
