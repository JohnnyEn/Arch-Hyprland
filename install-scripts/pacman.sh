#!/bin/bash

set -o pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)" || exit 1
cd -- "$SCRIPT_DIR/.." || exit 1
source "$SCRIPT_DIR/Global_functions.sh"
source "$SCRIPT_DIR/package-lists.sh"

LOG="Install-Logs/install-$(date +%d-%H%M%S)_pacman.log"
printf '%s Updating the system and installing prerequisites.\n' "$INFO" | tee -a "$LOG"
sudo pacman -Syu --needed "${bootstrap_packages[@]}" 2>&1 | tee -a "$LOG"
