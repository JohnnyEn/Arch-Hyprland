#!/bin/bash

set -o pipefail

helper="$1"
case "$helper" in
    yay|paru) ;;
    *) printf 'Expected the yay or paru helper.\n' >&2; exit 1 ;;
esac

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)" || exit 1
cd -- "$SCRIPT_DIR/.." || exit 1
source "$SCRIPT_DIR/Global_functions.sh"

if [[ -n "$ISAUR" ]]; then
    exit 0
fi

LOG="$PWD/Install-Logs/install-$(date +%d-%H%M%S)_$helper.log"
if pacman -Si "$helper" >/dev/null 2>&1; then
    install_package_pacman "$helper" "$LOG"
else
    checkout=$(mktemp -d)
    trap 'rm -rf -- "$checkout"' EXIT
    trap 'exit 130' INT
    trap 'exit 143' TERM
    printf '%s Building %s-bin from the AUR. See %s\n' "$INFO" "$helper" "$LOG" | tee -a "$LOG"
    git clone --depth=1 "https://aur.archlinux.org/$helper-bin.git" "$checkout" 2>&1 | tee -a "$LOG"
    (cd -- "$checkout" && makepkg -si) 2>&1 | tee -a "$LOG"
fi

if ! command -v "$helper" >/dev/null 2>&1; then
    printf '%s %s is missing after installation. See %s\n' "$ERROR" "$helper" "$LOG" | tee -a "$LOG" >&2
    exit 1
fi
