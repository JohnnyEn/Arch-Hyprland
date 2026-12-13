#!/bin/bash

set -o pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)" || exit 1
cd -- "$SCRIPT_DIR/.." || exit 1
source "$SCRIPT_DIR/Global_functions.sh"
source "$SCRIPT_DIR/package-lists.sh"

LOG="Install-Logs/00_CHECK-$(date +%d-%H%M%S)_installed.log"
required=("${bootstrap_packages[@]}" "${hyprland_packages[@]}" "${audio_packages[@]}")
for profile in "$@"; do
    case "$profile" in
        dots) required+=("${dotfiles_packages[@]}" "${dotfiles_fonts[@]}") ;;
        portals) required+=("${portal_packages[@]}") ;;
        *) printf '%s Unknown package profile %s\n' "$ERROR" "$profile" >&2; exit 1 ;;
    esac
done

missing=0
for package in "${required[@]}"; do
    if ! package_installed "$package"; then
        printf '%s Missing required package %s\n' "$ERROR" "$package" | tee -a "$LOG" >&2
        missing=1
    fi
done
if (( missing )); then
    exit 1
fi

if command -v Hyprland >/dev/null 2>&1; then
    Hyprland --version 2>&1 | tee -a "$LOG"
elif command -v hyprland >/dev/null 2>&1; then
    hyprland --version 2>&1 | tee -a "$LOG"
else
    printf '%s No Hyprland executable found in PATH.\n' "$ERROR" | tee -a "$LOG" >&2
    exit 1
fi
printf '%s All required packages for the selected profile are installed.\n' "$OK" | tee -a "$LOG"
