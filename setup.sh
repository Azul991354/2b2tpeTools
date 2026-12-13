#!/usr/bin/env bash

if [ -z "${BASH_VERSION:-}" ]; then
    if command -v bash >/dev/null 2>&1; then
        exec bash "$0" "$@"
    fi
    printf 'This script needs bash.\n' >&2
    exit 1
fi
                                                                       set -u
set -o pipefail

LEGACY_TOOLS_HOME="$(printenv 2BTPETOOLS_HOME 2>/dev/null || true)"
TOOLS_HOME="${B2TPETOOLS_HOME:-${LEGACY_TOOLS_HOME:-${HOME:-/tmp}/.2b2tpeTools}}"
LOG_DIR="$TOOLS_HOME/logs"
LOG="$LOG_DIR/setup.log"

if ! mkdir -p "$LOG_DIR" 2>/dev/null; then
    LOG_DIR="."
    LOG="./setup.log"
fi
: > "$LOG" 2>/dev/null || LOG="/tmp/2b2tpeTools-setup.log"

if [[ -t 1 ]]; then
    R=$'\033[0m';  B=$'\033[1m';  D=$'\033[2m'
    RED=$'\033[31m'; GRN=$'\033[32m'; YEL=$'\033[33m'
    CYN=$'\033[36m'; MAG=$'\033[35m'; BGR=$'\033[92m'; BRD=$'\033[91m'
else
    R=; B=; D=; RED=; GRN=; YEL=; CYN=; MAG=; BGR=; BRD=
fi

log()  { printf '[%s] %s\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" "$*" >>"$LOG"; }
hr()   { printf '%s%s%s\n' "$D" "────────────────────────────────────────────────────────────" "$R"; }
step() { printf '\n%s▶ %s%s\n' "$B$CYN" "$1" "$R"; log "STEP: $1"; }
ok()   { printf '  %s+%s %s\n' "$BGR" "$R" "$1"; log "OK: $1"; }
bad()  { printf '  %s-%s %s\n' "$BRD" "$R" "$1"; log "FAIL: $1"; }
warn() { printf '  %s!%s %s\n' "$YEL" "$R" "$1"; log "WARN: $1"; }
info() { printf '  %s·%s %s\n' "$D" "$R" "$1"; log "INFO: $1"; }

on_exit() {
    local rc=$?
    printf '\n%sFull log: %s%s\n' "$D" "$LOG" "$R"
    exit "$rc"
}
trap on_exit EXIT

printf '%s\n' "$CYN$B"
cat <<'EOF'
  ┌───────────────────────────────────────────────────────────┐
  │  2b2tpeTools · setup                                      │
  │  ONE-TIME INSTALL.                                        │
  │  Installs only what the script imports from PyPI.         │
  └───────────────────────────────────────────────────────────┘
EOF
printf '%s' "$R"
info "Stdlib modules are left alone: they ship with Python."
sleep 3

PY=""
for cand in python3 python; do
    if command -v "$cand" >/dev/null 2>&1; then
        PY="$(command -v "$cand")"
        break
    fi
done

install_python() {
    warn "Python not found, trying the system package manager"
    local cmd=""
    if command -v pkg      >/dev/null 2>&1; then cmd="pkg install -y python"
    elif command -v apt-get >/dev/null 2>&1; then cmd="sudo apt-get update && sudo apt-get install -y python3 python3-pip python3-venv"
    elif command -v dnf     >/dev/null 2>&1; then cmd="sudo dnf install -y python3 python3-pip"
    elif command -v yum     >/dev/null 2>&1; then cmd="sudo yum install -y python3 python3-pip"
    elif command -v pacman  >/dev/null 2>&1; then cmd="sudo pacman -Sy --noconfirm python python-pip"
    elif command -v zypper  >/dev/null 2>&1; then cmd="sudo zypper install -y python3 python3-pip"
    elif command -v apk     >/dev/null 2>&1; then cmd="sudo apk add python3 py3-pip"
    elif command -v brew    >/dev/null 2>&1; then cmd="brew install python"
    else
        bad "No supported package manager found."
        return 1
    fi
    log "CMD: $cmd"
    if eval "$cmd" >>"$LOG" 2>&1; then
        ok "Python installed"
        for cand in python3 python; do                                             command -v "$cand" >/dev/null 2>&1 && { PY="$(command -v "$cand")"; return 0; }
        done
    fi
    return 1
}

step "Python"
if [[ -z "$PY" ]]; then
    install_python || { bad "No Python, cannot continue."; exit 1; }
fi
ok "interpreter: $PY"
info "version: $("$PY" -V 2>&1)"

step "pip"
if ! "$PY" -m pip --version >/dev/null 2>&1; then
    warn "pip missing, bootstrapping"
    if command -v pkg >/dev/null 2>&1; then
        "$PY" -m ensurepip --upgrade >>"$LOG" 2>&1 || pkg install -y python >>"$LOG" 2>&1
    else
        "$PY" -m ensurepip --upgrade >>"$LOG" 2>&1
    fi
fi
if "$PY" -m pip --version >/dev/null 2>&1; then
    ok "pip: $("$PY" -m pip --version 2>&1 | head -n1)"
else                                                                       bad "pip unavailable even with ensurepip. Install python3-pip manually."                                                                      exit 1
fi

PIP_EXTRA=()
pip_try() {
    local pkg="$1"
    "$PY" -m pip install --upgrade --no-input --disable-pip-version-check \
        ${PIP_EXTRA[@]+"${PIP_EXTRA[@]}"} "$pkg" >>"$LOG" 2>&1
}

install_pkg() {
    local pkg="$1" tailtxt repo_pkg="$2"
    log "PIP: $pkg (extra: ${PIP_EXTRA[*]:-none})"
                                                                           pip_try "$pkg" && return 0

    tailtxt="$(tail -n 40 "$LOG")"

    if [[ ${#PIP_EXTRA[@]} -eq 0 ]]; then
        if grep -qi 'externally-managed' <<<"$tailtxt"; then
            warn "externally managed env (PEP 668) -> --break-system-packages"
            PIP_EXTRA=(--break-system-packages)
            pip_try "$pkg" && return 0
        elif grep -qiE 'permission denied|could not install packages|not writable' <<<"$tailtxt"; then
            warn "no write permission -> --user"
            PIP_EXTRA=(--user)
            pip_try "$pkg" && return 0
        fi                                                                 fi

    if [[ -n "$repo_pkg" ]] && command -v pkg >/dev/null 2>&1; then
        warn "retrying through the Termux repository ($repo_pkg)"
        pkg install -y "$repo_pkg" >>"$LOG" 2>&1 && return 0
    fi
    return 1
}

verify_mod() {
    local cand
    for cand in $1; do
        if "$PY" -c "import $cand; print($cand.__file__)" >>"$LOG" 2>&1; then
            echo "$cand"
            return 0
        fi
    done
    return 1
}

PKGS=(colorama dnspython bedrockpy 'websockets<12')
CANDIDATES=("colorama" "dns.resolver" "bedrock" "websockets")
REPO=("python-colorama" "python-dnspython" "" "python-websockets")
WHY=("CLI colors"
     "DNS resolution (dns.resolver)"
     "Bedrock session backend, provides module 'bedrock'"
     "session backend transport, capped below 12")

FAILED=()
step "Third-party dependencies (${#PKGS[@]})"
for i in "${!PKGS[@]}"; do
    pkg="${PKGS[$i]}"; cands="${CANDIDATES[$i]}"; repo="${REPO[$i]}"
    printf '  %s·%s %s(%s)%s\n' "$D" "$R" "$pkg " "$WHY[$i]" "$R"
                                                                           if install_pkg "$pkg" "$repo"; then
        if resolved="$(verify_mod "$cands")"; then
            ok "$pkg  (module: $resolved)"
        else
            bad "$pkg installed but none of these import: $cands"
            FAILED+=("$pkg")
        fi
    else
        bad "$pkg could not be installed"
        tail -n 8 "$LOG" | sed 's/^/      /' | while IFS= read -r l; do printf '%s%s%s\n' "$D" "$l" "$R"; done
        FAILED+=("$pkg")
    fi
done                                                                   
step "Smoke test"
if [[ ${#FAILED[@]} -eq 0 ]]; then
    ws_major="$("$PY" -c 'import websockets; print(websockets.__version__.split(".")[0])' 2>>"$LOG")"
    if [[ -n "${ws_major:-}" ]] && (( ws_major >= 12 )); then
        bad "websockets major $ws_major is >= 12, bedrockpy needs < 12"
        FAILED+=("websockets-version")                                     else
        ok "websockets version compatible (major ${ws_major:-?})"
    fi

    if "$PY" -c "from bedrock.server import Server; print(Server)" >>"$LOG" 2>&1; then
        ok "bedrock.server.Server imports"
    else
        bad "bedrock.server.Server does not import"
        FAILED+=("bedrock-api")
    fi

    if "$PY" -c "import colorama, dns.resolver, bedrock, websockets" >>"$LOG" 2>&1; then
        ok "all modules import in one process"
    else
        bad "combined import fails"
        FAILED+=("combined-import")
    fi
else
    warn "skipped, dependencies incomplete"
fi

hr
if [[ ${#FAILED[@]} -eq 0 ]]; then
    printf '%s  ALL INSTALLED AND VERIFIED  %s\n' "$B$BGR" "$R"
    hr
    printf '%s  ONE-TIME INSTALL DONE. Run 2b2tpeTools.py with the interpreter above:%s\n' "$D" "$R"
    printf '  %s%s%s\n' "$B$BGR" "$PY" "$R"
    printf '%s  (on Termux, run: termux-fix-shebang on the .py file first)%s\n' "$D" "$R"
    log "RESULT: success"
    exit 0
else
    printf '%s  %d ITEM(S) FAILED: %s  %s\n' "$B$BRD" "${#FAILED[@]}" "${FAILED[*]}" "$R"
    hr
    printf '  %sCheck the log, this is not a success.%s\n' "$YEL" "$R"
    printf '  %s%s%s\n' "$D" "$LOG" "$R"
    log "RESULT: failure (${FAILED[*]})"
    exit 1
fi
