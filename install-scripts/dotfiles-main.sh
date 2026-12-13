#!/bin/bash

set -o pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)" || exit 1
DOTS_URL="https://github.com/JohnnyEn/Hyprland-Dots.git"
DOTS_COMMIT="91e5e9a250baf64bf3b2ea29dd042caa9af49123"

log_dir="$SCRIPT_DIR/../Install-Logs"
mkdir -p -- "$log_dir" || exit 1
LOG="$(mktemp "$log_dir/dotfiles-XXXXXXXX.log")" || exit 1

fail() {
    printf '[ERROR] %s See %s\n' "$1" "$LOG" | tee -a "$LOG" >&2
    exit "${2:-1}"
}

checkout=""
if [[ -n "${HYPRLAND_DOTS_DIR:-}" ]]; then
    checkout="$(cd -- "$HYPRLAND_DOTS_DIR" 2>>"$LOG" && pwd -P)" ||
        fail "Cannot open local Hyprland-Dots checkout: $HYPRLAND_DOTS_DIR."
    git_root="$(git -C "$checkout" rev-parse --show-toplevel 2>>"$LOG")" ||
        fail "Local Hyprland-Dots path is not a Git checkout: $checkout."
    if [[ "$git_root" != "$checkout" || ! -f "$checkout/copy.sh" || ! -s "$checkout/copy.sh" || -L "$checkout/copy.sh" ]]; then
        fail "Expected a Hyprland-Dots checkout root with a nonempty copy.sh: $checkout."
    fi
fi

work_dir="$(mktemp -d)" || fail "Could not create a temporary dotfiles directory."
trap 'rm -rf -- "$work_dir"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
work_dir="$(cd -- "$work_dir" && pwd -P)" || fail "Could not open the temporary dotfiles directory."

if [[ -n "$checkout" ]]; then
    revision=$(git -C "$checkout" rev-parse --verify HEAD 2>/dev/null) || revision=local
    changes=$(git -C "$checkout" status --porcelain) || fail "Could not read the local Hyprland-Dots checkout status."
    if [[ "$revision" != local && -n "$changes" ]]; then
        revision="$revision-dirty"
    fi
    printf '[INFO] Using local Hyprland-Dots checkout %s (%s)\n' "$checkout" "$revision" | tee -a "$LOG"
    # Include working tree changes and untracked files without sharing Git metadata.
    excludes=(--anchored --exclude=./.git --exclude=./.worktrees --exclude=./Copy-Logs)
    if [[ "$work_dir" == "$checkout/"* ]]; then
        excludes+=(--exclude="./${work_dir#"$checkout"/}")
    fi
    if ! tar -C "$checkout" "${excludes[@]}" -cf - . 2>>"$LOG" |
        tar -C "$work_dir" -xf - 2>>"$LOG"; then
        fail "Could not copy the local Hyprland-Dots checkout."
    fi
else
    revision="$DOTS_COMMIT"
    printf '[INFO] Fetching Hyprland-Dots commit %s\n' "$DOTS_COMMIT" | tee -a "$LOG"
    git -C "$work_dir" init --quiet >>"$LOG" 2>&1 ||
        fail "Could not initialize the temporary dotfiles checkout."
    git -C "$work_dir" fetch --quiet --depth=1 --no-tags "$DOTS_URL" "$DOTS_COMMIT" >>"$LOG" 2>&1 ||
        fail "Could not fetch Hyprland-Dots commit $DOTS_COMMIT from $DOTS_URL."
    git -C "$work_dir" checkout --quiet --detach "$DOTS_COMMIT" >>"$LOG" 2>&1 ||
        fail "Could not check out Hyprland-Dots commit $DOTS_COMMIT."
fi

cd -- "$work_dir" || fail "Could not enter the prepared dotfiles directory."
[[ -f copy.sh && -s copy.sh && ! -L copy.sh ]] || fail "The prepared dotfiles directory has no usable copy.sh."
HYPRLAND_DOTS_REVISION="$revision" HYPRLAND_DOTS_LOG="$LOG" bash ./copy.sh --no-repo-update ||
    fail "Hyprland-Dots copy.sh did not complete successfully." "$?"
