#!/bin/sh
# Migration : déplace les données existantes DANS le dossier local
# smart-computer, sans rien retélécharger.
#
#   ./scripts/migrate_into_smart_computer.sh           mode "check" (défaut) :
#                          liste ce qui serait déplacé, sans rien modifier
#   ./scripts/migrate_into_smart_computer.sh --apply   déplace effectivement
#
# Sources déplacées (si elles existent) -> destination dans <smart-computer> :
#   ~/.hermes            -> .hermes            (agent Hermes : config, .env, skills)
#   ~/.hermes_local      -> .hermes_local      (espaces pro/privé, cache, KB, clés)
#   ~/.ollama            -> .ollama            (modèles Ollama, OLLAMA_MODELS=.ollama/models)
#   ~/.local/bin/uv      -> .local/bin/uv      (binaire uv)
#   ~/.local/share/uv    -> .local/share/uv    (Python managés par uv)
#   ~/.ia/hermes_local   -> .hermes_local      (legacy : racine "ia/" des anciens postes)
#   ~/.ia/ollama         -> .ollama            (legacy : modèles Ollama dans ~/.ia)
#
# Si la destination existe déjà, les contenus sont fusionnés (cp -a) puis la
# source est supprimée uniquement après copie réussie. Rien n'est bloquant :
# un échec produit un avertissement, jamais un arrêt.

SCRIPT_DIR=$(CDPATH= cd -P "$(dirname "$0")" && pwd)
REPO_DIR=$(CDPATH= cd -P "$SCRIPT_DIR/.." && pwd)

MODE="check"
if [ "$1" = "--apply" ]; then
    MODE="apply"
elif [ -n "$1" ] && [ "$1" != "--check" ]; then
    echo "Usage : $0 [--check|--apply]"
    exit 2
fi

warn() { echo "⚠ $*"; }
info() { echo "ℹ $*"; }
ok()   { echo "[OK] $*"; }

move_dir() { # move_dir <src> <dst> : déplace ou fusionne un dossier
    _src="$1"; _dst="$2"
    if [ ! -e "$_src" ]; then
        info "[check] $_src : absent, rien à faire"
        return 0
    fi
    if [ "$MODE" = "check" ]; then
        if [ -e "$_dst" ]; then
            info "[check] $_src -> $_dst (fusion, destination existe déjà)"
        else
            info "[check] $_src -> $_dst (déplacement)"
        fi
        return 0
    fi
    mkdir -p "$(dirname "$_dst")"
    if [ -e "$_dst" ]; then
        info "Fusion de $_src dans $_dst ..."
        if cp -a "$_src/." "$_dst/" 2>/dev/null; then
            rm -rf "$_src" && ok "$_src fusionné dans $_dst (source supprimée)" \
                || warn "copie OK mais source non supprimée : $_src (à retirer à la main)"
        else
            warn "échec de la copie de $_src vers $_dst — source conservée, non bloquant"
        fi
    else
        if mv "$_src" "$_dst" 2>/dev/null; then
            ok "$_src -> $_dst"
        else
            warn "échec du déplacement de $_src vers $_dst — tentative copie..."
            if cp -a "$_src" "$_dst" 2>/dev/null && rm -rf "$_src"; then
                ok "$_src copié dans $_dst (source supprimée)"
            else
                warn "$_src conservé en place, non bloquant"
            fi
        fi
    fi
}

echo "=========================================="
echo "Migration dans le dossier smart-computer (mode: $MODE)"
echo "=========================================="
echo "Dossier cible : $REPO_DIR"
echo ""

move_dir "$HOME/.hermes"          "$REPO_DIR/.hermes"
move_dir "$HOME/.hermes_local"    "$REPO_DIR/.hermes_local"
move_dir "$HOME/.local/bin/uv"    "$REPO_DIR/.local/bin/uv"
move_dir "$HOME/.local/share/uv"  "$REPO_DIR/.local/share/uv"
# Legacy "ia/" : racine utilisée sur les anciens postes (les variables
# utilisateur Windows HERMES_BASE_DIR / OLLAMA_MODELS pointaient vers ~/.ia)
move_dir "$HOME/.ia/hermes_local" "$REPO_DIR/.hermes_local"
move_dir "$HOME/.ia/ollama"       "$REPO_DIR/.ollama"
# ~/.ollama n'est souvent qu'un symlink vers ~/.ia/ollama : une fois les
# modèles migrés, le lien est cassé et on le retire (sans toucher la cible)
if [ -L "$HOME/.ollama" ]; then
    if [ "$MODE" = "check" ]; then
        info "[check] $HOME/.ollama est un symlink -> sera supprimé après migration de ~/.ia/ollama"
    elif [ -d "$REPO_DIR/.ollama/models" ]; then
        rm "$HOME/.ollama" && ok "symlink ~/.ollama supprimé (modèles désormais dans .ollama/models)" \
            || warn "impossible de supprimer le symlink ~/.ollama (à retirer à la main)"
    else
        move_dir "$HOME/.ollama" "$REPO_DIR/.ollama"
    fi
fi

echo ""
if [ "$MODE" = "apply" ]; then
    export HERMES_HOME="$REPO_DIR/.hermes"
    export HERMES_BASE_DIR="$REPO_DIR/.hermes_local"
    export OLLAMA_MODELS="$REPO_DIR/.ollama/models"
    info "Variables attendues dans vos prochains shells :"
    info "  export HERMES_HOME=$HERMES_HOME"
    info "  export HERMES_BASE_DIR=$HERMES_BASE_DIR"
    info "  export OLLAMA_MODELS=$OLLAMA_MODELS"
    # Windows : rendre la migration persistante (variables utilisateur du registre)
    if command -v setx >/dev/null 2>&1; then
        REPO_DIR_WIN=$(cygpath -w "$REPO_DIR" 2>/dev/null || echo "$REPO_DIR")
        setx HERMES_HOME "$REPO_DIR_WIN\\.hermes" >/dev/null 2>&1 \
            && ok "variable utilisateur HERMES_HOME mise à jour" || warn "setx HERMES_HOME a échoué"
        setx HERMES_BASE_DIR "$REPO_DIR_WIN\\.hermes_local" >/dev/null 2>&1 \
            && ok "variable utilisateur HERMES_BASE_DIR mise à jour" || warn "setx HERMES_BASE_DIR a échoué"
        setx OLLAMA_MODELS "$REPO_DIR_WIN\\.ollama\\models" >/dev/null 2>&1 \
            && ok "variable utilisateur OLLAMA_MODELS mise à jour" || warn "setx OLLAMA_MODELS a échoué"
        # le binaire uv a été déplacé dans .local/bin : l'ajouter au PATH utilisateur
        PATH_USER=$(powershell -NoProfile -Command "[Environment]::GetEnvironmentVariable('PATH','User')" 2>/dev/null)
        case ";$PATH_USER;" in
            *";$REPO_DIR_WIN\\.local\\bin;"*) info "PATH utilisateur contient déjà .local\\bin" ;;
            *) setx PATH "$PATH_USER;$REPO_DIR_WIN\\.local\\bin" >/dev/null 2>&1 \
                   && ok "PATH utilisateur += $REPO_DIR_WIN\\.local\\bin" || warn "setx PATH a échoué" ;;
        esac
    fi
    info "Puis : ./scripts/update.sh --apply  (met à jour uv, venv, modèles sans retélécharger)"
else
    info "Mode check terminé : aucune modification effectuée."
    info "Pour déplacer : ./scripts/migrate_into_smart_computer.sh --apply"
fi

exit 0
