#!/bin/sh
set -u

C_R=''; C_G=''; C_Y=''; C_B=''; C_N=''
if [ -t 1 ]; then
    C_R=$(printf '\033[0;31m')
    C_G=$(printf '\033[0;32m')
    C_Y=$(printf '\033[1;33m')
    C_B=$(printf '\033[1m')
    C_N=$(printf '\033[0m')
fi

REPO_DIR=$(CDPATH= cd -P "$(dirname "$0")/.." && pwd)

DRY_RUN=0
CHECK_ONLY=0
ASSUME_YES=0
UI=0            # 1 = fenêtre TUI avec barre de progression par tâche
UI_FORCE=0
UI_OFF=0
UI_LINES=0
UI_TASKS=""
UI_LOG=""
LOG_LAST=""
SKIP_AGENT=0
SKIP_OLLAMA=0
SKIP_MODELS=0
SKIP_VENV=0
SKIP_KEYS=0
WITH_VISION=0
FAILED=0
AGENT_OK=0
HERMES_PROVIDER=''
HERMES_MODEL=''

OS_KIND=linux
IS_WINDOWS=0
case "$(uname -s)" in
    MINGW*|MSYS*|CYGWIN*) IS_WINDOWS=1; OS_KIND=windows ;;
    Darwin) OS_KIND=macos ;;
esac

# Tout vit DANS le dossier local smart-computer (REPO_DIR) : aucun fichier
# n'est créé hors du dépôt (surchargeable via les variables d'environnement).
HERMES_HOME=${HERMES_HOME:-$REPO_DIR/.hermes}
HERMES_BASE_DIR=${HERMES_BASE_DIR:-$REPO_DIR/.hermes_local}
VENV_DIR=${HERMES_VENV_DIR:-$REPO_DIR/.venv}
OLLAMA_MODELS=${OLLAMA_MODELS:-$REPO_DIR/.ollama/models}
UV_INSTALL_DIR=${UV_INSTALL_DIR:-$REPO_DIR/.local/bin}
UV_PYTHON_INSTALL_DIR=${UV_PYTHON_INSTALL_DIR:-$REPO_DIR/.local/share/uv/python}
export HERMES_HOME HERMES_BASE_DIR OLLAMA_MODELS UV_INSTALL_DIR UV_PYTHON_INSTALL_DIR
OLLAMA_HOST=${OLLAMA_HOST:-http://127.0.0.1:11434}
MODEL_GEN='qwen3.5:2b'
MODEL_EMB='bge-m3'
MODEL_VISION='glm-ocr'
HERMES_INSTALL_SH='https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.sh'
HERMES_INSTALL_PS1='https://raw.githubusercontent.com/NousResearch/hermes-agent/main/scripts/install.ps1'
OLLAMA_INSTALL_SH='https://ollama.com/install.sh'
UV_INSTALL_SH='https://astral.sh/uv/install.sh'
UV_INSTALL_PS1='https://astral.sh/uv/install.ps1'

# --- Versions : dernière release de chaque logiciel + compatibilité avec le projet ---
# Versions minimales requises par le projet (vérifiées par --check et après installation).
PY_MIN='3.12'            # venv projet Python 3.12 (conventions du dépôt : pas de syntaxe postérieure)
UV_MIN='0.4.0'           # uv venv --python 3.12 + uv pip install -r requirements.txt
OLLAMA_MIN='0.5.0'       # API /api/generate, /api/embed, /api/tags + modèles qwen3.5 / bge-m3
WINDOWS_MIN_BUILD=22000  # Windows 11 (build 22000+)

UV_REPO='astral-sh/uv'
OLLAMA_REPO='ollama/ollama'
HERMES_REPO='NousResearch/hermes-agent'

# Dernières releases résolues à l'exécution (vide = échec de résolution -> canal par défaut)
UV_TAG=''
OLLAMA_TAG=''
HERMES_TAG=''

http_get() {
    # Point unique pour les appels HTTP (surchargeable dans les tests).
    curl -fsSL --max-time 15 "$1"
}

latest_release_tag() {
    # latest_release_tag <owner/repo> -> tag de la dernière release (ex. v0.9.9), vide si échec
    _json=$(http_get "https://api.github.com/repos/$1/releases/latest" 2>/dev/null) || return 1
    [ -n "$_json" ] || return 1
    printf '%s' "$_json" | grep -o '"tag_name"[[:space:]]*:[[:space:]]*"[^"]*"' | head -n 1 | sed 's/.*"\([^"]*\)"$/\1/'
}

ver_ge() {
    # ver_ge <version> <min> -> 0 si version >= min (comparaison sémver simplifiée, POSIX)
    _va=$(printf '%s' "$1" | sed -e 's/^v//' -e 's/[^0-9.].*$//' -e 's/\.$//')
    _vb=$(printf '%s' "$2" | sed -e 's/^v//' -e 's/[^0-9.].*$//' -e 's/\.$//')
    _oa="$_va"; _ob="$_vb"
    while [ -n "$_oa" ] || [ -n "$_ob" ]; do
        _fa=${_oa%%.*}; if [ "$_oa" = "$_fa" ]; then _oa=''; else _oa=${_oa#*.}; fi
        _fb=${_ob%%.*}; if [ "$_ob" = "$_fb" ]; then _ob=''; else _ob=${_ob#*.}; fi
        _fa=$(printf '%s' "$_fa" | tr -cd '0-9'); _fb=$(printf '%s' "$_fb" | tr -cd '0-9')
        [ -z "$_fa" ] && _fa=0
        [ -z "$_fb" ] && _fb=0
        [ "$_fa" -gt "$_fb" ] && return 0
        [ "$_fa" -lt "$_fb" ] && return 1
    done
    return 0
}

tool_version() {
    # tool_version <commande> -> première version trouvée dans "<commande> --version", vide sinon
    "$1" --version 2>/dev/null | head -n 1 | grep -o '[0-9][0-9.]*' | head -n 1
}

python3_fonctionnel() {
    # Vrai python3 : sous Windows, l'alias "python3" du Microsoft Store existe
    # (command -v réussit) mais ne s'exécute pas et imprime une invite Store.
    command -v python3 >/dev/null 2>&1 && python3 -c 'import sys' >/dev/null 2>&1
}

ollama_version() {
    # Version du client Ollama : "ollama --version" émet des "Warning: ..." sur
    # stdout quand le serveur n'est pas démarré — on n'en garde que la version.
    ollama --version 2>/dev/null | grep -o '[0-9][0-9.]*' | head -n 1
}

resolve_latest_tags() {
    UV_TAG=$(latest_release_tag "$UV_REPO" 2>/dev/null) || UV_TAG=''
    OLLAMA_TAG=$(latest_release_tag "$OLLAMA_REPO" 2>/dev/null) || OLLAMA_TAG=''
    HERMES_TAG=$(latest_release_tag "$HERMES_REPO" 2>/dev/null) || HERMES_TAG=''
}

check_tool_compat() {
    # check_tool_compat <label> <commande> <version> <min> : OK/ERREUR + FAILED si sous le min
    _label="$1"; _cmd="$2"; _ver="$3"; _min="$4"
    if [ -z "$_ver" ]; then
        warn "$_label : version inconnue (commande $_cmd absente ou muette) — non vérifié"
        return 0
    fi
    if ver_ge "$_ver" "$_min"; then
        ok "$_label $_ver >= $_min (compatible projet)"
    else
        err "$_label $_ver < $_min requis par le projet — mettez à jour $_cmd"
        FAILED=1
    fi
}

step_versions() {
    resolve_latest_tags
    step "Versions : dernières releases connues + compatibilité avec le projet"
    if [ -n "$UV_TAG" ]; then
        say "  uv       : dernière release $UV_TAG (min $UV_MIN)"
        check_tool_compat uv uv "$UV_TAG" "$UV_MIN"
    else
        warn "  uv       : dernière release inconnue (API GitHub ?) — install.sh (canal latest) puis vérif post-install"
    fi
    if [ -n "$OLLAMA_TAG" ]; then
        say "  ollama   : dernière release $OLLAMA_TAG (min $OLLAMA_MIN)"
        check_tool_compat ollama ollama "$OLLAMA_TAG" "$OLLAMA_MIN"
    else
        warn "  ollama   : dernière release inconnue — installateur latest puis vérif post-install"
    fi
    if [ -n "$HERMES_TAG" ]; then
        say "  hermes   : dernière release $HERMES_TAG (installateur épinglé sur ce tag)"
    else
        warn "  hermes   : dernière release inconnue — repli sur la branche main"
    fi
    if python3_fonctionnel; then
        check_tool_compat python3 python3 "$(tool_version python3)" "$PY_MIN"
    else
        say "  python3  : absent ou stub Microsoft Store — uv installera Python $PY_MIN dans le venv projet"
    fi
    if command -v uv >/dev/null 2>&1; then check_tool_compat uv uv "$(tool_version uv)" "$UV_MIN"; fi
    if command -v ollama >/dev/null 2>&1; then check_tool_compat ollama ollama "$(ollama_version)" "$OLLAMA_MIN"; fi
    if [ "$IS_WINDOWS" -eq 1 ]; then
        _wv=$(cmd.exe //c ver 2>/dev/null | grep -o '[0-9][0-9]*\.[0-9][0-9]*\.[0-9][0-9]*' | head -n 1)
        _wb=${_wv##*.}
        if [ -n "$_wb" ] && [ "$_wb" -ge "$WINDOWS_MIN_BUILD" ]; then
            ok "Windows build $_wb >= $WINDOWS_MIN_BUILD (Windows 11)"
        else
            err "Windows build '${_wb:-inconnu}' < $WINDOWS_MIN_BUILD : Windows 11 requis par le projet"
            FAILED=1
        fi
    fi
}

say()  { if [ "$UI" -eq 1 ]; then printf '%s\n' "$*" >>"$UI_LOG"; LOG_LAST="$*"; else printf '%s\n' "$*"; fi; }
ok()   { if [ "$UI" -eq 1 ]; then printf '[OK] %s\n' "$*" >>"$UI_LOG"; LOG_LAST="[OK] $*"; else printf '%s[OK]%s %s\n' "$C_G" "$C_N" "$*"; fi; }
warn() { if [ "$UI" -eq 1 ]; then printf '[!!] %s\n' "$*" >>"$UI_LOG"; LOG_LAST="[!!] $*"; else printf '%s[!!]%s %s\n' "$C_Y" "$C_N" "$*"; fi; }
err()  {
    # Diagnostic sur stdout (et non stderr) : les lanceurs qui capturent la sortie
    # (exe ps2exe, agents, CI) préfixent chaque ligne stderr de "ERROR:" ; un
    # message attendu ("Échec du téléchargement de X") ne doit pas être présenté
    # comme une erreur système supplémentaire. Le stderr des commandes exécutées
    # est capturé proprement par run()/pipe() ci-dessous.
    if [ "$UI" -eq 1 ]; then printf '[ERREUR] %s\n' "$*" >>"$UI_LOG"; LOG_LAST="[ERREUR] $*"; else printf '%s[ERREUR]%s %s\n' "$C_R" "$C_N" "$*"; fi
}
STEP_N=0
STEP_TOTAL=12   # prereq, versions, uv, agent, ollama, models, venv, dirs, methodo, keys, verify, summary
step() { # en-tête d'étape numérotée (la barre globale est affichée par run_step après l'étape)
    STEP_N=$((STEP_N+1))
    if [ "$UI" -eq 1 ]; then
        printf '== Etape %s/%s : %s ==\n' "$STEP_N" "$STEP_TOTAL" "$*" >>"$UI_LOG"
        LOG_LAST="== Etape $STEP_N/$STEP_TOTAL : $* =="
        ui_render
    else
        printf '\n%s== Étape %s/%s : %s ==%s\n' "$C_B" "$STEP_N" "$STEP_TOTAL" "$*" "$C_N"
    fi
}
substep() { # en-tête de sous-section, sans numéro d'étape (ex. "Clé 1/2 : ...")
    if [ "$UI" -eq 1 ]; then
        printf '== %s ==\n' "$*" >>"$UI_LOG"; LOG_LAST="== $* =="; ui_render
    else
        printf '\n%s-- %s --%s\n' "$C_B" "$*" "$C_N"
    fi
}
progress_global() { # barre de progression globale, mode texte uniquement (la TUI a déjà la sienne)
    [ "$UI" -eq 0 ] || return 0
    [ "$STEP_N" -gt 0 ] || return 0
    _g=$(( STEP_N * 100 / STEP_TOTAL ))
    [ "$_g" -gt 100 ] && _g=100
    printf '%s[progression]%s %s %s%% (%s/%s étapes)\n' "$C_B" "$C_N" "$(bar_str "$_g")" "$_g" "$STEP_N" "$STEP_TOTAL"
}

# --- Fenêtre TUI : barre de progression par tâche (ANSI, POSIX, sans dépendance) ---
t_get() { eval "printf '%s' \"\${T_$1_$2:-}\""; }
t_set() { eval "T_$1_$2=\"\$3\""; }

bar_str() { # barre 20 cases : bar_str <pct>
    _p=$1; [ "$_p" -gt 100 ] && _p=100; [ "$_p" -lt 0 ] && _p=0
    _f=$(( _p * 20 / 100 )); _e=$(( 20 - _f ))
    _s='['; _i=0
    while [ "$_i" -lt "$_f" ]; do _s="${_s}#"; _i=$((_i+1)); done
    _i=0
    while [ "$_i" -lt "$_e" ]; do _s="${_s}-"; _i=$((_i+1)); done
    printf '%s]' "$_s"
}

ui_register() { # ui_register <id> <nom>
    UI_TASKS="$UI_TASKS $1"
    t_set "$1" NAME "$2"; t_set "$1" PCT 0; t_set "$1" STATE pend
}

ui_init() {
    [ "$UI" -eq 1 ] || return 0
    UI_LOG=$(mktemp "${TMPDIR:-/tmp}/setup_hermes_ui.XXXXXX")
    ui_register prereq   "Prerequis"
    ui_register versions "Versions & compat"
    ui_register uv       "uv"
    ui_register agent    "Agent Hermes"
    ui_register ollama   "Ollama"
    ui_register models   "Modeles Ollama"
    ui_register venv     "Venv Python 3.12"
    ui_register dirs     "Dossiers pro/prive"
    ui_register methodo  "Methodologie"
    ui_register keys     "Cles API"
    ui_register verify   "Verification"
    UI_LINES=0
    ui_render
}

ui_begin() { [ "$UI" -eq 1 ] || return 0; t_set "$1" STATE run; t_set "$1" PCT 1; ui_render; }
ui_end()   { [ "$UI" -eq 1 ] || return 0; t_set "$1" STATE ok;  t_set "$1" PCT 100; ui_render; }
ui_fail()  { [ "$UI" -eq 1 ] || return 0; t_set "$1" STATE fail; ui_render; }
ui_sub()   { # ui_sub <tâche> <fait> <total> : progression intra-étape
    [ "$3" -gt 0 ] 2>/dev/null || return 0
    _sp=$(( $2 * 100 / $3 ))
    if [ "$UI" -eq 1 ]; then
        t_set "$1" PCT "$_sp"
        ui_render
    else
        printf '  progression : %s %s%% (%s/%s)\n' "$(bar_str "$_sp")" "$_sp" "$2" "$3"
    fi
}

ui_render() {
    [ "$UI" -eq 1 ] || return 0
    if [ "$UI_LINES" -gt 0 ]; then printf '\033[%dA' "$UI_LINES"; fi
    _n=0; _sum=0
    for _t in $UI_TASKS; do _n=$((_n+1)); _sum=$((_sum + $(t_get "$_t" PCT))); done
    if [ "$_n" -gt 0 ]; then _all=$((_sum/_n)); else _all=0; fi
    _W=60
    _bd="+$(printf '%*s' $((_W-2)) '' | tr ' ' '-')+"
    _line() {
        _c="$1"; _pad=$(( _W - 2 - ${#_c} )); [ "$_pad" -lt 0 ] && _pad=0
        printf '|%s%*s|\n' "$_c" "$_pad" ''
    }
    _act=$(tail -n 1 "$UI_LOG" 2>/dev/null)
    # Troncature byte-safe pour l'UTF-8 : couper à 40 octets peut amputer un
    # caractère accentué (é, —) et produire une séquence invalide ; on retire
    # les octets non imprimables de queue (LC_ALL=C => tout octet >= 0x80).
    _act=$(printf '%.40s' "${_act:-...}" | LC_ALL=C sed 's/[^[:print:][:space:]]*$//')
    printf '%s\n' "$_bd"
    _line "  Hermes Local - installation"
    _line "  Global  $(bar_str "$_all") ${_all}%"
    _line "  $(printf '%*s' $((_W-6)) '' | tr ' ' '-')"
    for _t in $UI_TASKS; do
        _p=$(t_get "$_t" PCT); _st=$(t_get "$_t" STATE)
        case "$_st" in ok) _m='OK';; run) _m='>>';; fail) _m='XX';; *) _m='--';; esac
        _line "  ${_m} $(printf '%-20.20s' "$(t_get "$_t" NAME)") $(bar_str "$_p") ${_p}%"
    done
    _line "  $(printf '%*s' $((_W-6)) '' | tr ' ' '-')"
    _line "  activite: $(printf '%-40.40s' "${_act:-...}")"
    printf '%s\n' "$_bd"
    UI_LINES=$(( _n + 7 ))
}

run_step() { # run_step <id-tâche> <fonction-étape>
    _id="$1"; _fn="$2"; _before=$FAILED
    ui_begin "$_id"
    "$_fn"
    if [ "$FAILED" -gt "$_before" ]; then ui_fail "$_id"; else ui_end "$_id"; fi
    progress_global
}

usage() {
    cat <<'USAGE'
setup_hermes.sh — lanceur tout-en-un pour Hermes Local

Télécharge et installe tout ce qui est nécessaire :
  - l'agent Hermes (Nous Research)
  - uv (gestionnaire de paquets Python)
  - Ollama + les modèles locaux (qwen3.5:2b, bge-m3, ...)
  - le venv projet Python 3.12 + requirements.txt
  - les dossiers <smart-computer>/.hermes_local (espace pro / espace privé)
Puis accompagne pas à pas le renseignement des clés API dans <smart-computer>/.hermes/.env.
Tout est contenu dans le dossier local smart-computer : agent Hermes
(<smart-computer>/.hermes), données (<smart-computer>/.hermes_local),
venv (<smart-computer>/.venv), modèles Ollama (<smart-computer>/.ollama/models),
uv (<smart-computer>/.local). Aucun fichier n'est créé hors du dossier.
L'exécution se déroule en 12 étapes numérotées, chacune suivie d'une barre de
progression globale ; en mode texte (sortie redirigée, agent, CI), les
sous-étapes affichent aussi leur progression (modèle 1/2, etc.).

Usage :
  ./scripts/setup_hermes.sh [options]

Options :
  -y, --yes          mode non interactif (conserve les clés existantes)
      --dry-run      affiche les actions sans rien exécuter
      --check        résout les dernières releases de chaque logiciel et vérifie
                     leur compatibilité avec le projet, sans rien installer
      --progress     force la fenêtre de progression (barre par tâche), même sans TTY
      --no-progress  désactive la fenêtre de progression (logs texte seuls)
      --hermes-provider <p>  configure le provider par défaut de Hermes (hermes config set provider)
      --hermes-model <m>     configure le modèle par défaut de Hermes (hermes config set model)
      --skip-agent   ne pas installer l'agent Hermes
      --skip-ollama  ne pas installer ni démarrer Ollama
      --skip-models  ne pas télécharger les modèles Ollama
      --skip-venv    ne pas créer le venv projet
      --skip-keys    ne pas guider le renseignement des clés API
      --with-vision  télécharger aussi le modèle vision glm-ocr
  -h, --help         affiche cette aide

Variables d'environnement :
  HERMES_HOME       dossier de configuration d'Hermes (défaut : <smart-computer>/.hermes)
  HERMES_BASE_DIR   dossier de données local       (défaut : <smart-computer>/.hermes_local)
  HERMES_VENV_DIR   venv projet                   (défaut : <smart-computer>/.venv)
  OLLAMA_MODELS     stockage des modèles Ollama   (défaut : <smart-computer>/.ollama/models)
  OLLAMA_HOST       hôte Ollama                   (défaut : http://127.0.0.1:11434)

POSIX strict (sh) — fonctionne sous Linux, macOS et Git Bash/MSYS2 (Windows 11).
USAGE
}

# Sortie stderr des commandes : la plupart des outils (uv, ollama, git, winget...)
# écrivent leur progression sur stderr. Les lanceurs qui capturent la sortie
# préfixent alors chaque ligne de "ERROR:", y compris les barres de progression
# normales. En mode texte, run()/pipe() capturent donc le stderr, le rejouent
# filtré sur stdout en cas de succès (progression "pulling ..." retirée), et le
# rejouent avec [ERREUR] en cas d'échec. Résultat : aucune fuite stderr, et le
# code de retour est propagé tel quel.
replay_ok() { # replay_ok <fichier> : stderr d'une commande réussie -> stdout, nettoyé
    [ -s "$1" ] || return 0
    tr '\r' '\n' <"$1" \
        | grep -v '^[[:space:]]*$' \
        | grep -v '^pulling [0-9a-f][0-9a-f]*:' \
        | tail -n 60 \
        | while IFS= read -r _l; do printf '  %s\n' "$_l"; done
}

replay_fail() { # replay_fail <fichier> : stderr d'une commande échouée -> stdout avec [ERREUR]
    [ -s "$1" ] || return 0
    tr '\r' '\n' <"$1" \
        | grep -v '^[[:space:]]*$' \
        | tail -n 80 \
        | while IFS= read -r _l; do printf '%s[ERREUR]%s %s\n' "$C_R" "$C_N" "$_l"; done
}

run() {
    if [ "$DRY_RUN" -eq 1 ]; then
        if [ "$UI" -eq 1 ]; then
            printf '[dry-run] %s\n' "$*" >>"$UI_LOG"; LOG_LAST="[dry-run] $*"; ui_render
        else
            printf '%s[dry-run]%s %s\n' "$C_Y" "$C_N" "$*"
        fi
    elif [ "$UI" -eq 1 ]; then
        "$@" >>"$UI_LOG" 2>&1
    else
        _re=$(mktemp "${TMPDIR:-/tmp}/setup_hermes_err.XXXXXX")
        _rc=0
        "$@" 2>"$_re" || _rc=$?
        if [ "$_rc" -eq 0 ]; then replay_ok "$_re"; else replay_fail "$_re"; fi
        rm -f "$_re"
        return "$_rc"
    fi
}

# Restreint un fichier/dossier secret au compte courant.
# Sous Windows 11 (git-bash/MSYS), chmod est quasi sans effet : on utilise
# icacls (ACL explicite). Sous POSIX : chmod 600 / 700.
_windows() {
    case "$(uname -s 2>/dev/null)" in MINGW*|MSYS*|CYGWIN*) return 0;; esac
    [ -n "${OS:-}" ] && case "$OS" in Windows*) return 0;; esac
    return 1
}

restreindre_fichier() {
    if [ "$DRY_RUN" -eq 1 ]; then printf '[dry-run] restreint %s (600 / ACL)\n' "$1"; return 0; fi
    if _windows && command -v icacls >/dev/null 2>&1; then
        icacls "$1" /inheritance:r /grant:r "%USERNAME%:(R,W)" >/dev/null 2>&1
    else
        chmod 600 "$1" 2>/dev/null
    fi
}

restreindre_dossier() {
    if [ "$DRY_RUN" -eq 1 ]; then printf '[dry-run] restreint %s (700 / ACL)\n' "$1"; return 0; fi
    if _windows && command -v icacls >/dev/null 2>&1; then
        icacls "$1" /inheritance:r /grant:r "%USERNAME%:(OI)(CI)(R,W)" >/dev/null 2>&1
    else
        chmod 700 "$1" 2>/dev/null
    fi
}

pipe() {
    if [ "$DRY_RUN" -eq 1 ]; then
        if [ "$UI" -eq 1 ]; then
            printf '[dry-run] sh -c %s\n' "'$1'" >>"$UI_LOG"; LOG_LAST="[dry-run] $1"; ui_render
        else
            printf '%s[dry-run]%s sh -c %s\n' "$C_Y" "$C_N" "'$1'"
        fi
    elif [ "$UI" -eq 1 ]; then
        sh -c "$1" >>"$UI_LOG" 2>&1
    else
        _re=$(mktemp "${TMPDIR:-/tmp}/setup_hermes_err.XXXXXX")
        _rc=0
        sh -c "$1" 2>"$_re" || _rc=$?
        if [ "$_rc" -eq 0 ]; then replay_ok "$_re"; else replay_fail "$_re"; fi
        rm -f "$_re"
        return "$_rc"
    fi
}

ollama_up() {
    curl -s -o /dev/null "$OLLAMA_HOST/api/tags"
}

model_present() {
    curl -s "$OLLAMA_HOST/api/tags" | grep -q "\"name\": *\"$1\""
}

read_secret() {
    printf '%s' "$1"
    if [ "$DRY_RUN" -eq 1 ]; then
        printf '(ignorée en dry-run)\n'
        READ_VALUE=''
        return 0
    fi
    if stty -echo 2>/dev/null; then
        read -r READ_VALUE
        stty echo 2>/dev/null
        printf '\n'
    else
        read -r READ_VALUE
    fi
}

ask_yn() {
    _q="$1"; _def="$2"
    if [ "$ASSUME_YES" -eq 1 ] || [ "$DRY_RUN" -eq 1 ]; then
        if [ "$DRY_RUN" -eq 1 ]; then
            printf '%s[dry-run] %s (défaut : %s)\n' "$C_Y" "$_q" "$_def"
        fi
        [ "$_def" = "o" ] && return 0 || return 1
    fi
    while :; do
        printf '%s [%s] : ' "$_q" "$_def"
        read -r _ans
        [ -z "$_ans" ] && _ans="$_def"
        case "$_ans" in
            o|O|oui|yes|y) return 0 ;;
            n|N|non|no)    return 1 ;;
            *) printf 'Répondez par o ou n.\n' ;;
        esac
    done
}

upsert_env() {
    _f="$1"; _k="$2"; _v="$3"
    if [ "$DRY_RUN" -eq 1 ]; then
        printf '%s[dry-run]%s écrirait %s=*** dans %s\n' "$C_Y" "$C_N" "$_k" "$_f"
        return 0
    fi
    _t="${_f}.tmp.$$"
    if [ -f "$_f" ]; then
        grep -v "^${_k}=" "$_f" > "$_t" || :
    else
        : > "$_t"
    fi
    printf '%s=%s\n' "$_k" "$_v" >> "$_t"
    mv "$_t" "$_f"
    restreindre_fichier "$_f"
}

step_prereqs() {
    step "Prérequis"
    if command -v git >/dev/null 2>&1; then ok "git : $(git --version 2>/dev/null)"; else err "git est requis"; FAILED=1; fi
    if command -v curl >/dev/null 2>&1; then ok "curl : $(curl --version 2>/dev/null | head -n 1)"; else err "curl est requis"; FAILED=1; fi
    if python3_fonctionnel; then
        ok "python3 : $(python3 --version 2>/dev/null)"
        check_tool_compat python3 python3 "$(tool_version python3)" "$PY_MIN"
    elif command -v python3 >/dev/null 2>&1; then
        warn "python3 est le stub Microsoft Store (alias inactif) — uv installera Python $PY_MIN dans le venv projet"
    else
        warn "python3 introuvable — uv installera Python $PY_MIN dans le venv projet"
    fi
}

step_uv() {
    step "uv (gestionnaire de paquets Python)"
    export PATH="$REPO_DIR/.local/bin:$HOME/.local/bin:$PATH"
    if command -v uv >/dev/null 2>&1; then
        ok "uv déjà installé : $(uv --version 2>/dev/null)"
        return 0
    fi
    if [ -n "$UV_TAG" ]; then
        say "Installation de uv $UV_TAG (dernière release résolue)..."
    else
        say "Installation de uv (canal latest)..."
    fi
    if [ "$IS_WINDOWS" -eq 1 ]; then
        if [ -n "$UV_TAG" ]; then
            run powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "irm $UV_INSTALL_PS1 | iex -Version $UV_TAG" || run powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "irm $UV_INSTALL_PS1 | iex"
        else
            run powershell.exe -NoProfile -ExecutionPolicy Bypass -Command "irm $UV_INSTALL_PS1 | iex"
        fi
    else
        if [ -n "$UV_TAG" ]; then
            pipe "curl -LsSf --proto '=https' --tlsv1.2 $UV_INSTALL_SH | sh -s -- --version $UV_TAG" || pipe "curl -LsSf --proto '=https' --tlsv1.2 $UV_INSTALL_SH | sh"
        else
            pipe "curl -LsSf --proto '=https' --tlsv1.2 $UV_INSTALL_SH | sh"
        fi
    fi
    export PATH="$REPO_DIR/.local/bin:$HOME/.local/bin:$PATH"
    if [ "$DRY_RUN" -eq 1 ]; then
        ok "uv serait installé (dry-run)"
    elif command -v uv >/dev/null 2>&1; then
        ok "uv installé : $(uv --version 2>/dev/null)"
        check_tool_compat uv uv "$(tool_version uv)" "$UV_MIN"
    else
        err "uv introuvable après installation — ajoutez $REPO_DIR/.local/bin au PATH"
        FAILED=1
    fi
}

step_agent() {
    step "Agent Hermes (Nous Research)"
    if [ "$SKIP_AGENT" -eq 1 ]; then say "Installation de l'agent ignorée (--skip-agent)."; return 0; fi
    export PATH="$REPO_DIR/.local/bin:$HOME/.local/bin:$PATH"
    if command -v hermes >/dev/null 2>&1; then
        ok "Hermes déjà installé : $(hermes --version 2>/dev/null | head -n 1)"
        AGENT_OK=1
        return 0
    fi
    if [ -n "$HERMES_TAG" ]; then
        HERMES_INSTALL_SH="https://raw.githubusercontent.com/${HERMES_REPO}/${HERMES_TAG}/scripts/install.sh"
        HERMES_INSTALL_PS1="https://raw.githubusercontent.com/${HERMES_REPO}/${HERMES_TAG}/scripts/install.ps1"
        say "Agent Hermes : dernière release $HERMES_TAG — installateur épinglé sur ce tag (et non plus sur la branche main)."
    else
        warn "Dernière release Hermes non résolue — repli sur la branche main."
    fi
    say "Téléchargement et installation de l'agent Hermes (environnement isolé, séparé du venv projet)..."
    run mkdir -p "$HERMES_HOME"
    if [ "$IS_WINDOWS" -eq 1 ]; then
        _tmp="${TMPDIR:-/tmp}/hermes-install.ps1"
        run curl -fsSL "$HERMES_INSTALL_PS1" -o "$_tmp"
        _ps1="$_tmp"
        if command -v cygpath >/dev/null 2>&1; then _ps1=$(cygpath -w "$_tmp"); fi
        run powershell.exe -NoProfile -ExecutionPolicy Bypass -File "$_ps1"
    else
        pipe "curl -fsSL $HERMES_INSTALL_SH | sh"
    fi
    export PATH="$REPO_DIR/.local/bin:$HOME/.local/bin:$PATH"
    if [ "$DRY_RUN" -eq 1 ]; then
        ok "Hermes serait installé (dry-run)"
        AGENT_OK=1
    elif command -v hermes >/dev/null 2>&1; then
        ok "Hermes installé : $(hermes --version 2>/dev/null | head -n 1)"
        say "  (release visée : ${HERMES_TAG:-main})"
        AGENT_OK=1
    else
        err "La commande 'hermes' est introuvable — relancez ce script dans un nouveau terminal (le PATH a changé)"
        FAILED=1
    fi
}

step_ollama() {
    step "Ollama (moteur de modèles locaux)"
    if [ "$SKIP_OLLAMA" -eq 1 ]; then say "Étape Ollama ignorée (--skip-ollama)."; return 0; fi
    if [ "$IS_WINDOWS" -eq 1 ] && ! command -v ollama >/dev/null 2>&1; then
        if [ -x "$HOME/AppData/Local/Programs/Ollama/ollama.exe" ]; then
            PATH="$HOME/AppData/Local/Programs/Ollama:$PATH"
            export PATH
        fi
    fi
    if command -v ollama >/dev/null 2>&1; then
        ok "Ollama déjà installé : $(ollama_version)"
        check_tool_compat ollama ollama "$(ollama_version)" "$OLLAMA_MIN"
    else
        say "Installation d'Ollama..."
        if [ "$IS_WINDOWS" -eq 1 ]; then
            if command -v winget >/dev/null 2>&1; then
                run winget install --id Ollama.Ollama -e --accept-source-agreements --accept-package-agreements
            else
                warn "winget introuvable — installez Ollama manuellement : https://ollama.com/download/windows"
            fi
        elif [ "$OS_KIND" = "macos" ]; then
            if command -v brew >/dev/null 2>&1; then
                run brew install ollama
            else
                warn "brew introuvable — installez Ollama manuellement : https://ollama.com/download/mac"
            fi
        else
            pipe "curl -fsSL $OLLAMA_INSTALL_SH | sh"
        fi
        if [ "$DRY_RUN" -eq 1 ]; then
            ok "Ollama serait installé (dry-run)"
        elif command -v ollama >/dev/null 2>&1; then
            ok "Ollama installé : $(ollama_version)"
            [ -n "$OLLAMA_TAG" ] && say "  (dernière release connue : $OLLAMA_TAG)"
            check_tool_compat ollama ollama "$(ollama_version)" "$OLLAMA_MIN"
        else
            err "Ollama n'a pas pu être installé automatiquement"
            FAILED=1
        fi
    fi
    if ollama_up; then
        ok "Le serveur Ollama répond déjà sur $OLLAMA_HOST"
    else
        say "Démarrage du serveur Ollama en arrière-plan..."
        run mkdir -p "$HERMES_BASE_DIR/logs" "$OLLAMA_MODELS"
        if [ "$DRY_RUN" -eq 1 ]; then
            printf '%s[dry-run]%s nohup ollama serve >%s/logs/ollama.log 2>&1 &\n' "$C_Y" "$C_N" "$HERMES_BASE_DIR"
        else
            nohup ollama serve >"$HERMES_BASE_DIR/logs/ollama.log" 2>&1 &
            _i=0
            while [ "$_i" -lt 30 ]; do
                ollama_up && break
                _i=$((_i+1))
                sleep 1
            done
        fi
        if ollama_up; then
            ok "Serveur Ollama actif sur $OLLAMA_HOST"
        elif [ "$DRY_RUN" -eq 1 ]; then
            ok "Serveur Ollama serait démarré (dry-run)"
        else
            warn "Ollama ne répond pas encore — sous Windows, ouvrez l'application Ollama ; sinon : ollama serve"
        fi
    fi
}

step_models() {
    step "Téléchargement des modèles Ollama"
    if [ "$SKIP_OLLAMA" -eq 1 ] || [ "$SKIP_MODELS" -eq 1 ]; then
        say "Téléchargement des modèles ignoré."
        return 0
    fi
    # Modèle de génération adapté à CETTE machine (profil léger/standard/confort,
    # surchargeable via HERMES_MODELE_GENERATION_*) ; repli sur MODEL_GEN figé.
    # (stdlib uniquement : python3 suffit, le venv projet n'existe pas encore à cette étape)
    _py=""
    if [ -n "${VENV_PY:-}" ] && [ -x "$VENV_PY" ]; then _py="$VENV_PY"
    elif command -v python3 >/dev/null 2>&1; then _py="python3"; fi
    if [ -n "$_py" ]; then
        # Renouvellement du catalogue vivant selon l'offre Ollama (best-effort :
        # l'installateur est déjà une opération réseau explicite ; en cas d'échec
        # -> catalogue embarqué)
        if "$_py" -c "import requests" >/dev/null 2>&1; then
            _cat=$("$_py" -c "from hermes_local.systeme.catalogue_modeles import renouveler_catalogue; r = renouveler_catalogue(); print('Catalogue renouvelé : %d famille(s) parcourue(s), %d modèle(s) vérifié(s)%s%s' % (r['familles'], r['verifies'], ' — ajoutés : ' + ', '.join(r['ajoutes']) if r['ajoutes'] else '', ' — introuvables : ' + ', '.join(r['desactives']) if r['desactives'] else ''))" 2>/dev/null || true)
            if [ -n "$_cat" ]; then
                say "$_cat"
            else
                say "Catalogue non renouvelé (réseau indisponible) — utilisation du catalogue embarqué."
            fi
        else
            say "requests indisponible : catalogue embarqué utilisé sans renouvellement."
        fi
        _gen=$("$_py" -c "from hermes_local.systeme.ressources import modele_conseille; print(modele_conseille()['modele'])" 2>/dev/null || true)
        if [ -n "$_gen" ]; then
            say "Modèle de génération conseillé pour cette machine : $_gen"
            MODEL_GEN="$_gen"
        fi
    fi
    _models="$MODEL_GEN $MODEL_EMB"
    if [ "$WITH_VISION" -eq 1 ]; then _models="$_models $MODEL_VISION"; fi
    if ! ollama_up; then
        warn "Serveur Ollama injoignable — à télécharger manuellement une fois Ollama démarré :"
        for _m in $_models; do say "  ollama pull $_m"; done
        return 0
    fi
    _total=0; for _x in $_models; do _total=$((_total+1)); done
    _i=0
    for _m in $_models; do
        _i=$((_i+1))
        ui_sub models "$_i" "$_total"
        if model_present "$_m"; then
            ok "$_m déjà présent"
        else
            say "Téléchargement de $_m ($_i/$_total — peut être long)..."
            run ollama pull "$_m" || { err "Échec du téléchargement de $_m"; FAILED=1; }
        fi
    done
    # Benchmark local de TOUS les modèles de génération installés (best-effort :
    # mesure réelle tok/s + RAM, médiane de runs, alimente la sélection ;
    # ~15-45 s par modèle selon matériel)
    if [ -n "${_py:-}" ]; then
        say "Benchmark local des modèles de génération installés (mesure réelle, médiane de runs)..."
        _bench=$("$_py" -c "from hermes_local.systeme.benchmark import bench_catalogue; r = bench_catalogue(); txt = ', '.join('%s -> %s tok/s' % (k, v['tok_s']) for k, v in sorted(r['resultats'].items(), key=lambda x: -x[1]['tok_s'])); print('Benchmark : ' + (txt if txt else 'aucun modèle de génération installé mesurable'))" 2>/dev/null || true)
        if [ -n "$_bench" ]; then
            say "$_bench"
        else
            say "Benchmark non exécuté (non bloquant) — relancer plus tard : cli.py ressources bench"
        fi
    fi
}

step_venv() {
    step "Environnement virtuel projet (Python 3.12, isolé de l'interpréteur Hermes)"
    if [ "$SKIP_VENV" -eq 1 ]; then say "Création du venv ignorée (--skip-venv)."; return 0; fi
    if [ "$IS_WINDOWS" -eq 1 ]; then VENV_PY="$VENV_DIR/Scripts/python.exe"; else VENV_PY="$VENV_DIR/bin/python"; fi
    REPO_FOR_PY="$REPO_DIR"
    if [ "$IS_WINDOWS" -eq 1 ] && command -v cygpath >/dev/null 2>&1; then REPO_FOR_PY=$(cygpath -w "$REPO_DIR"); fi
    if [ "$DRY_RUN" -eq 0 ] && [ -x "$VENV_PY" ] && "$VENV_PY" -c "import sys; sys.path.insert(0, r'$REPO_FOR_PY'); import hermes_local.core.config" 2>/dev/null; then
        ok "venv déjà présent et fonctionnel — conservé (réinstallation sans perte de dépendances)"
        # Windows : les scripts (verify.sh...) appellent `python3` ; un venv Windows
        # ne fournit que python.exe -> fournir aussi python3.exe
        if [ "$IS_WINDOWS" -eq 1 ] && [ ! -e "$VENV_DIR/Scripts/python3.exe" ]; then
            cp "$VENV_DIR/Scripts/python.exe" "$VENV_DIR/Scripts/python3.exe" \
                && ok "python3.exe ajouté dans le venv (alias de python.exe)" \
                || warn "impossible de créer python3.exe dans le venv"
        fi
    else
        run uv venv "$VENV_DIR" --python 3.12 || { err "Échec de la création du venv $VENV_DIR"; FAILED=1; return 1; }
        ui_sub venv 1 2
        # Windows : argostranslate 1.9.2 épingle sentencepiece==0.1.99, qui n'a pas de
        # wheel cp312 win_amd64 (build from source échoue sans compilateur) -> override 0.2.3
        OVR_ARGS=""
        if [ "$IS_WINDOWS" -eq 1 ]; then
            OVR_FILE="$VENV_DIR/.sentencepiece-override.txt"
            printf 'sentencepiece==0.2.3\n' > "$OVR_FILE"
            OVR_ARGS="--override $OVR_FILE"
        fi
        run env VIRTUAL_ENV="$VENV_DIR" uv pip install -r "$REPO_DIR/requirements.txt" $OVR_ARGS || { err "Échec de l'installation des dépendances"; FAILED=1; }
        ui_sub venv 2 2
    fi
    if [ "$DRY_RUN" -eq 0 ]; then
        if [ "$IS_WINDOWS" -eq 1 ]; then VENV_PY="$VENV_DIR/Scripts/python.exe"; else VENV_PY="$VENV_DIR/bin/python"; fi
        REPO_FOR_PY="$REPO_DIR"
        if [ "$IS_WINDOWS" -eq 1 ] && command -v cygpath >/dev/null 2>&1; then REPO_FOR_PY=$(cygpath -w "$REPO_DIR"); fi
        if [ -x "$VENV_PY" ]; then
            check_tool_compat "venv python" "$VENV_PY" "$(tool_version "$VENV_PY")" "$PY_MIN"
            if "$VENV_PY" -c "import sys; sys.path.insert(0, r'$REPO_FOR_PY'); import hermes_local.core.config" 2>/dev/null; then
                ok "Module config importable avec le venv projet"
            else
                warn "hermes_local/core/config.py non importable avec $VENV_PY"
            fi
            if "$VENV_PY" -c "import sys; sys.path.insert(0, r'$REPO_FOR_PY'); import hermes_local.core.ia_local, hermes_local.core.hermes_integration" 2>/dev/null; then
                ok "Pipelines importables (hermes_local.core) avec le venv projet"
            else
                warn "hermes_local/core non importable (dépendances manquantes ?) — ./scripts/verify.sh diagnostique"
            fi
        fi
    fi
}

step_dirs() {
    step "Dossiers de données (espace pro / espace privé)"
    run mkdir -p "$HERMES_BASE_DIR/cache" "$HERMES_BASE_DIR/logs" "$HERMES_BASE_DIR/models" \
        "$HERMES_BASE_DIR/kb/vector_db" \
        "$HERMES_BASE_DIR/espace_pro/documents" "$HERMES_BASE_DIR/espace_pro/notes" "$HERMES_BASE_DIR/espace_pro/projets" \
        "$HERMES_BASE_DIR/espace_prive/notes" "$HERMES_BASE_DIR/espace_prive/taches" "$HERMES_BASE_DIR/espace_prive/idees" \
        "$HERMES_BASE_DIR/tri/input" "$HERMES_BASE_DIR/espace_prive/verrouille"
    run restreindre_dossier "$HERMES_BASE_DIR"
    run restreindre_dossier "$HERMES_BASE_DIR/espace_prive/verrouille"
    say "Dossiers prêts sous $HERMES_BASE_DIR"
}

step_methodo() {
    step "Méthodologie & pipelines (installées dans Hermes et le dossier local)"
    _skill_dir="$HERMES_HOME/skills/hermes-local"
    _skill_file="$_skill_dir/SKILL.md"
    if [ "$DRY_RUN" -eq 1 ]; then
        printf '%s[dry-run]%s écrirait le skill %s\n' "$C_Y" "$C_N" "$_skill_file"
    elif [ -f "$_skill_file" ]; then
        warn "Skill déjà présent, conservé : $_skill_file"
    else
        mkdir -p "$_skill_dir"
        cat > "$_skill_file" <<'SKILL_EOF'
---
name: hermes-local
description: "Méthodologie Hermes Local — tout en local d'abord (cache, Ollama/bge-m3, Argos), API Mistral uniquement en dernier recours, espaces pro/privé sous <smart-computer>/.hermes_local"
---

# Hermes Local — méthodologie

## Chaîne de priorité (toujours locale d'abord)
1. Cache SQLite (<smart-computer>/.hermes_local/cache)
2. Ollama local (http://127.0.0.1:11434) — génération adaptée au profil machine
   (qwen3.5 par défaut ; modèle conseillé : `cli.py ressources modele`),
   embeddings bge-m3
3. Traduction hors ligne Argos Translate
4. API Mistral UNIQUEMENT en dernier recours, si MISTRAL_API_KEY est renseignée
   (opt-in explicite : par défaut, aucune donnée ne quitte la machine)

## Point d'entrée unique : la CLI du dépôt smart-computer
Toutes les fonctionnalités passent par `cli.py`, TOUJOURS avec le venv projet
Python 3.12 (jamais l'interpréteur système) :

    # Linux / macOS / Git Bash :
    cd <dépôt smart-computer> && source .venv/bin/activate
    # Windows (PowerShell) :
    cd $env:LOCALAPPDATA\hermes-local\smart-computer; .\.venv\Scripts\Activate.ps1

    python cli.py status                                   # état services + ressources machine
    python cli.py chat "..." [--model auto]                # génération locale (auto selon RAM libre)
    python cli.py translate --fichier doc.pdf --lang fr-en [--local-only] [--sensible]
    python cli.py analyse --fichier rapport.pdf --sortie analyse.md
    python cli.py kb add|search|ask|stats ...              # base de connaissances RAG locale
    python cli.py taches|notes|agenda|contacts|projets ... # espaces pro/privé
    python cli.py privacy --fichier doc.pdf               # détection PII avant tout traitement
    python cli.py encrypt|decrypt|grep-enc ...             # chiffrement local
    python cli.py serve                                    # API loopback 127.0.0.1 (token requis)
    python cli.py --help                                   # toutes les commandes

Les scripts de examples/ (traduction_document.py, analyser_document.py,
organisateur_notes.py...) existent, mais la CLI unifiée est la voie recommandée.

## Pont Python depuis Hermes (depuis la racine du dépôt)
    from hermes_local.core.hermes_integration import bridge, TaskConfig, TaskType
    result = bridge.execute_task(config, prompt="...")

## Chemins
- Dépôt : clone du dépôt ; sous Windows, %LOCALAPPDATA%\hermes-local\smart-computer
- Données : <smart-computer>/.hermes_local (dans le dossier du dépôt)
- Clés API : <smart-computer>/.hermes/.env (chmod 600) — jamais dans config.yaml

## Espaces
- Tri : <smart-computer>/.hermes_local/tri/input (entrée unique, `cli.py ingest`)
- Pro : <smart-computer>/.hermes_local/espace_pro (documents, notes, projets, contacts, KB pro)
- Privé : <smart-computer>/.hermes_local/espace_prive (notes, taches, idees, verrouille/ pour
  les sensibles, chiffrement `cli.py encrypt`, chmod 700)

## Secrets
Clés API dans <smart-computer>/.hermes/.env (chmod 600) — renseignées via ./scripts/setup_hermes.sh.
SKILL_EOF
        restreindre_dossier "$_skill_dir"
        restreindre_fichier "$_skill_file"
        ok "Skill 'hermes-local' installé (méthodologie apprise par Hermes) : $_skill_file"
    fi
    _cl="$HERMES_BASE_DIR/config_local.py"
    if [ "$DRY_RUN" -eq 1 ]; then
        printf '%s[dry-run]%s écrirait %s\n' "$C_Y" "$C_N" "$_cl"
    elif [ -f "$_cl" ]; then
        warn "Existe déjà, conservé : $_cl"
    else
        mkdir -p "$HERMES_BASE_DIR"
        cat > "$_cl" <<'CL_EOF'
from config import Config

# Personnalisation (voir config.py) :
# Config.OLLAMA_HOST = "http://127.0.0.1:11434"
# Config.MISTRAL_API_KEY = "votre_cle_api"
# Config.BASE_DIR = "chemin/vers/votre/dossier"
CL_EOF
        restreindre_fichier "$_cl"
        ok "Fichier de configuration local créé : $_cl"
    fi
}

step_verify() {
    step "Vérification (verify.sh)"
    if [ "$DRY_RUN" -eq 1 ]; then
        printf '%s[dry-run]%s exécuterait bash %s/scripts/verify.sh si demandé\n' "$C_Y" "$C_N" "$REPO_DIR"
        return 0
    fi
    if [ ! -f "$REPO_DIR/scripts/verify.sh" ]; then return 0; fi
    if ! command -v bash >/dev/null 2>&1; then warn "bash introuvable — scripts/verify.sh non exécuté"; return 0; fi
    if ask_yn "Exécuter ./scripts/verify.sh pour valider l'installation (modules, pipelines, Ollama) ?" o; then
        run bash "$REPO_DIR/scripts/verify.sh" || warn "scripts/verify.sh a signalé des points à corriger — voir le détail ci-dessus"
    fi
}

ask_provider_key() {
    _var="$1"; _url="$2"; _desc="$3"; _n="$4"; _total="$5"
    ENV_FILE="$HERMES_HOME/.env"
    PROJ_ENV="$REPO_DIR/.env"
    substep "Clé $_n/$_total : $_desc"
    say "  1. Ouvrez $_url et créez une clé API"
    say "  2. Collez-la ci-dessous (saisie masquée ; laissez vide pour passer)"
    read_secret "  $_var = "
    if [ -n "$READ_VALUE" ]; then
        if [ "$_var" = "OPENROUTER_API_KEY" ]; then
            case "$READ_VALUE" in
                sk-or-*) : ;;
                *) warn "Une clé OpenRouter commence normalement par sk-or- — vérifiez" ;;
            esac
        fi
        upsert_env "$ENV_FILE" "$_var" "$READ_VALUE"
        upsert_env "$PROJ_ENV" "$_var" "$READ_VALUE"
        ok "$_var enregistrée dans $ENV_FILE et ./.env (la valeur n'est jamais affichée ni loguée)"
    else
        say "  Étape passée (aucune clé saisie)."
    fi
    say ""
}

step_keys() {
    step "Clés API — accompagnement pas à pas dans Hermes"
    if [ "$SKIP_KEYS" -eq 1 ]; then say "Étape des clés ignorée (--skip-keys)."; return 0; fi
    ENV_FILE="$HERMES_HOME/.env"
    PROJ_ENV="$REPO_DIR/.env"
    run mkdir -p "$HERMES_HOME"
    run restreindre_dossier "$HERMES_HOME"
    say ""
    say "Hermes (Nous) sépare les secrets de la configuration :"
    say "  - clés API et tokens  ->  $ENV_FILE  (chmod 600, jamais commité)"
    say "  - tout le reste       ->  $HERMES_HOME/config.yaml"
    say "Ensuite :  hermes setup | hermes model | hermes doctor"
    say "ou à la main :  hermes config set <NOM_DE_CLE> <valeur>  (écrit dans .env)"
    say "ou non interactif :  ./scripts/setup_hermes.sh --hermes-provider <p> --hermes-model <m>"
    say ""
    run touch "$ENV_FILE"
    run restreindre_fichier "$ENV_FILE"
    ask_provider_key 'MISTRAL_API_KEY' 'https://console.mistral.ai/api-keys/' 'Mistral AI — provider Hermes + fallback API du projet (dernier recours)' 1 2
    ask_provider_key 'OPENROUTER_API_KEY' 'https://openrouter.ai/keys' 'OpenRouter — accès multi-modèles (clés en sk-or-)' 2 2
    if ask_yn "Ajouter une autre clé API (fournisseur personnalisé) ?" n; then
        printf '  Nom de la variable (ex. GOOGLE_API_KEY) : '
        read -r _cvar
        if printf '%s' "$_cvar" | grep -q '^[A-Z_][A-Z0-9_]*$'; then
            printf '  Page pour créer cette clé (URL, facultatif) : '
            read -r _curl
            if [ -n "$_curl" ]; then say "  1. Ouvrez $_curl"; fi
            read_secret "  $_cvar = "
            if [ -n "$READ_VALUE" ]; then
                upsert_env "$ENV_FILE" "$_cvar" "$READ_VALUE"
                upsert_env "$PROJ_ENV" "$_cvar" "$READ_VALUE"
                ok "$_cvar enregistrée dans $ENV_FILE et ./.env"
            fi
        else
            warn "Nom de variable invalide (majuscules/chiffres/_ uniquement) — ignoré"
        fi
        say ""
    fi
    run restreindre_fichier "$ENV_FILE"
    if [ -f "$PROJ_ENV" ]; then run restreindre_fichier "$PROJ_ENV"; fi
    say "Pour charger ces clés dans le shell courant :"
    say "  set -a; . $ENV_FILE; set +a"
    say ""
    if [ "$AGENT_OK" -eq 1 ] && [ "$UI" -eq 0 ]; then
        if ask_yn "Lancer maintenant 'hermes setup' pour choisir le provider et le modèle par défaut ?" n; then
            if [ "$DRY_RUN" -eq 1 ]; then
                printf '%s[dry-run]%s hermes setup\n' "$C_Y" "$C_N"
            else
                hermes setup
            fi
        fi
    fi
}

hermes_configure() {
    # Configure Hermes (provider / modèle par défaut) si demandé, sans interaction.
    if [ -z "$HERMES_PROVIDER" ] && [ -z "$HERMES_MODEL" ]; then return 0; fi
    if [ "$AGENT_OK" -ne 1 ]; then
        warn "--hermes-provider/--hermes-model ignorés : agent Hermes non installé (--skip-agent ?)"
        return 0
    fi
    if [ -n "$HERMES_PROVIDER" ]; then
        say "Configuration Hermes : provider par défaut = $HERMES_PROVIDER"
        run hermes config set provider "$HERMES_PROVIDER" || warn "échec de 'hermes config set provider' — à faire à la main : hermes setup"
    fi
    if [ -n "$HERMES_MODEL" ]; then
        say "Configuration Hermes : modèle par défaut = $HERMES_MODEL"
        run hermes config set model "$HERMES_MODEL" || warn "échec de 'hermes config set model' — à faire à la main : hermes model"
    fi
    run hermes doctor || true
}

step_summary() {
    if [ "$UI" -eq 1 ]; then
        ui_render
        UI=0
        printf '\n'
        if [ "$FAILED" -ne 0 ] && [ -n "$UI_LOG" ] && [ -f "$UI_LOG" ]; then
            say "Journal détaillé conservé : $UI_LOG"
        fi
    fi
    step "Récapitulatif"
    if [ "$AGENT_OK" -eq 1 ]; then say "Agent Hermes : installé"; else say "Agent Hermes : non installé"; fi
    if [ "$IS_WINDOWS" -eq 1 ]; then _act="$VENV_DIR/Scripts/activate"; else _act="$VENV_DIR/bin/activate"; fi
    say ""
    say "Prochaines étapes :"
    say "  1. Activer le venv projet :   source $_act"
    say "  2. Vérifier l'installation :  ./scripts/verify.sh"
    say "  3. Lancer Hermes :            hermes"
    say "  4. Charger les clés API :     set -a; . $HERMES_HOME/.env; set +a"
    say "  5. Ollama tourne sur $OLLAMA_HOST (sinon : ollama serve)"
    say ""
    say "Espaces : $HERMES_BASE_DIR/espace_pro et $HERMES_BASE_DIR/espace_prive"
    say "Clés API : $HERMES_HOME/.env (chmod 600) + ./.env du projet"
    if [ "$FAILED" -eq 0 ]; then
        ok "Terminé sans erreur."
    else
        warn "Terminé avec des erreurs — relisez les messages [ERREUR] ci-dessus."
    fi
}

main() {
    while [ $# -gt 0 ]; do
        case "$1" in
            -y|--yes)       ASSUME_YES=1 ;;
            --dry-run)      DRY_RUN=1 ;;
            --check)        CHECK_ONLY=1 ;;
            --progress)     UI_FORCE=1 ;;
            --no-progress)  UI_OFF=1 ;;
            --hermes-provider)
                [ $# -ge 2 ] || { err "--hermes-provider attend une valeur"; exit 2; }
                HERMES_PROVIDER="$2"; shift ;;
            --hermes-model)
                [ $# -ge 2 ] || { err "--hermes-model attend une valeur"; exit 2; }
                HERMES_MODEL="$2"; shift ;;
            --skip-agent)   SKIP_AGENT=1 ;;
            --skip-ollama)  SKIP_OLLAMA=1 ;;
            --skip-models)  SKIP_MODELS=1 ;;
            --skip-venv)    SKIP_VENV=1 ;;
            --skip-keys)    SKIP_KEYS=1 ;;
            --with-vision)  WITH_VISION=1 ;;
            -h|--help)      usage; exit 0 ;;
            *) err "Option inconnue : $1"; usage >&2; exit 2 ;;
        esac
        shift
    done

    export PATH="$REPO_DIR/.local/bin:$HOME/.local/bin:$PATH"

    # Windows : console en page de code UTF-8 (best effort) pour que les accents
    # s'affichent correctement au lieu du mojibake CP850 ("tÃ©lÃ©chargement"...).
    if [ "$IS_WINDOWS" -eq 1 ] && command -v chcp.com >/dev/null 2>&1; then
        chcp.com 65001 >/dev/null 2>&1 || :
    fi

    if [ "${SETUP_HERMES_UI:-0}" = "1" ]; then
        UI=1
    elif [ "$UI_FORCE" -eq 1 ]; then
        UI=1
    elif [ "$UI_OFF" -eq 0 ] && [ -t 1 ] && [ "$DRY_RUN" -eq 0 ]; then
        UI=1
    fi
    ui_init

    if [ "$UI" -eq 0 ]; then
        printf '\n%s==========================================%s\n' "$C_B" "$C_N"
        printf '%s   Hermes Local — lanceur tout-en-un%s\n' "$C_B" "$C_N"
        printf '%s==========================================%s\n\n' "$C_B" "$C_N"
    fi
    say "Dépôt : $REPO_DIR"
    say "OS : $OS_KIND | config Hermes : $HERMES_HOME | données : $HERMES_BASE_DIR | venv : $VENV_DIR"
    if [ "$DRY_RUN" -eq 1 ]; then warn "MODE DRY-RUN : aucune action ne sera exécutée"; fi

    run_step prereq step_prereqs
    run_step versions step_versions
    if [ "$CHECK_ONLY" -eq 1 ]; then
        if [ "$FAILED" -eq 0 ]; then
            ok "Compatibilité vérifiée — rien n'a été installé (--check)."
            exit 0
        else
            err "Compatibilité NON vérifiée — corrigez les points ci-dessus."
            exit 1
        fi
    fi
    run_step uv step_uv
    run_step agent step_agent
    run_step ollama step_ollama
    run_step models step_models
    run_step venv step_venv
    run_step dirs step_dirs
    run_step methodo step_methodo
    run_step keys step_keys
    hermes_configure
    run_step verify step_verify
    run_step summary step_summary

    if [ "$FAILED" -eq 0 ]; then
        if [ -n "$UI_LOG" ] && [ -f "$UI_LOG" ]; then rm -f "$UI_LOG"; fi
        exit 0
    else
        exit 1
    fi
}

if [ "${0##*/}" = "setup_hermes.sh" ]; then
    main "$@"
fi

