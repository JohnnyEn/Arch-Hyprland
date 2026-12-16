#!/bin/bash

set -o pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)" || exit 1
cd -- "$SCRIPT_DIR/.." || exit 1
source "$SCRIPT_DIR/Global_functions.sh"
source "$SCRIPT_DIR/package-lists.sh"

LOG="Install-Logs/install-$(date +%d-%H%M%S)_pacman.log"
# Add Steam's repository only for the desktop profile on x86_64.
if [[ "${1:-}" == --enable-multilib ]]; then
    [[ "$(uname -m)" == x86_64 ]] || exit 0
    pacman_conf=/etc/pacman.conf
    repos=$(pacman-conf --repo-list)
    if grep -Fxq multilib <<< "$repos"; then
        exit 0
    fi
    if [[ -f "$pacman_conf" ]] && grep -Eq '^[[:space:]]*#[[:space:]]*\[multilib\][[:space:]]*$' "$pacman_conf"; then
        sudo sed -i -E '
            /^[[:space:]]*#[[:space:]]*\[multilib\][[:space:]]*$/,/^[[:space:]]*#?[[:space:]]*\[/ {
                s/^[[:space:]]*#[[:space:]]*(\[multilib\])[[:space:]]*$/\1/
                s/^[[:space:]]*#[[:space:]]*(Include[[:space:]]*=.*)$/\1/
            }
        ' "$pacman_conf"
    else
        printf '\n[multilib]\nInclude = /etc/pacman.d/mirrorlist\n' | sudo tee -a "$pacman_conf" >/dev/null
    fi
    printf '%s Enabled the multilib repository for Steam.\n' "$INFO" | tee -a "$LOG"
    sudo pacman -Syu 2>&1 | tee -a "$LOG"
    exit
fi

printf '%s Updating the system and installing prerequisites.\n' "$INFO" | tee -a "$LOG"
sudo pacman -Syu --needed "${bootstrap_packages[@]}" 2>&1 | tee -a "$LOG"
