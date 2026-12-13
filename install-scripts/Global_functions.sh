#!/bin/bash
# 💫 https://github.com/JaKooLit 💫 #
# Global Functions for Scripts #

set -e

# Set some colors for output messages
OK="$(tput setaf 2)[OK]$(tput sgr0)"
ERROR="$(tput setaf 1)[ERROR]$(tput sgr0)"
NOTE="$(tput setaf 3)[NOTE]$(tput sgr0)"
INFO="$(tput setaf 4)[INFO]$(tput sgr0)"
WARN="$(tput setaf 1)[WARN]$(tput sgr0)"
CAT="$(tput setaf 6)[ACTION]$(tput sgr0)"
MAGENTA="$(tput setaf 5)"
ORANGE="$(tput setaf 214)"
WARNING="$(tput setaf 1)"
YELLOW="$(tput setaf 3)"
GREEN="$(tput setaf 2)"
BLUE="$(tput setaf 4)"
SKY_BLUE="$(tput setaf 6)"
RESET="$(tput sgr0)"

# Create Directory for Install Logs
if [ ! -d Install-Logs ]; then
    mkdir Install-Logs
fi

# Show progress function
show_progress() {
    local pid=$1
    local package_name=$2
    local spin_chars=("●○○○○○○○○○" "○●○○○○○○○○" "○○●○○○○○○○" "○○○●○○○○○○" "○○○○●○○○○" \
                      "○○○○○●○○○○" "○○○○○○●○○○" "○○○○○○○●○○" "○○○○○○○○●○" "○○○○○○○○○●") 
    local i=0

    tput civis || true
    printf "\r${NOTE} Installing ${YELLOW}%s${RESET} ..." "$package_name"

    while ps -p $pid &> /dev/null; do
        printf "\r${NOTE} Installing ${YELLOW}%s${RESET} %s" "$package_name" "${spin_chars[i]}"
        i=$(( (i + 1) % 10 ))  
        sleep 0.3  
    done

    printf "\n"
    tput cnorm || true
}



# Run the package manager and verify the resulting package state.
install_package_with() {
  local package="$1" log="$2" pid status
  shift 2

  stdbuf -oL "$@" -S --noconfirm "$package" >>"$log" 2>&1 &
  pid=$!
  show_progress "$pid" "$package"
  if wait "$pid" && pacman -Q "$package" >/dev/null 2>&1; then
    printf '%s Installed %s.\n' "$OK" "$package" | tee -a "$log"
  else
    status=$?
    printf '%s Could not install %s (exit %s). See %s\n' "$ERROR" "$package" "$status" "$log" | tee -a "$log" >&2
    return "$status"
  fi
}

install_package_pacman() {
  if pacman -Q "$1" >/dev/null 2>&1; then
    printf '%s %s is already installed.\n' "$INFO" "$1"
  else
    install_package_with "$1" "$2" sudo pacman
  fi
}

ISAUR="$(command -v yay || command -v paru || true)"

install_package() {
  if pacman -Q "$1" >/dev/null 2>&1; then
    printf '%s %s is already installed.\n' "$INFO" "$1"
  else
    install_package_f "$1" "$2"
  fi
}

install_package_f() {
  if [[ -z "$ISAUR" ]]; then
    printf '%s No AUR helper available to install %s. See %s\n' "$ERROR" "$1" "$2" | tee -a "$2" >&2
    return 1
  fi
  install_package_with "$1" "$2" "$ISAUR"
}

# Function for removing packages
uninstall_package() {
  local pkg="$1"

  # Checking if package is installed
  if pacman -Qi "$pkg" &>/dev/null; then
    echo -e "${NOTE} removing $pkg ..."
    if sudo pacman -R --noconfirm "$pkg" 2>&1 | tee -a "$LOG" && ! pacman -Qi "$pkg" &>/dev/null; then
      echo -e "\e[1A\e[K${OK} $pkg removed."
    else
      echo -e "\e[1A\e[K${ERROR} $pkg Removal failed. No actions required."
      return 1
    fi
  else
    echo -e "${INFO} Package $pkg not installed, skipping."
  fi
  return 0
}