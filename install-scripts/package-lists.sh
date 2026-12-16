#!/bin/bash
# Keep the package lists for installation and final validation in one place.

bootstrap_packages=(archlinux-keyring base-devel findutils git libnewt pciutils)
hyprland_packages=(hyprland hypridle hyprlock)
audio_packages=(pipewire pipewire-alsa pipewire-audio pipewire-pulse wireplumber)
portal_packages=(xdg-desktop-portal xdg-desktop-portal-gtk xdg-desktop-portal-hyprland)
rog_packages=(power-profiles-daemon asusctl supergfxctl rog-control-center)
dotfiles_fonts=(noto-fonts noto-fonts-emoji otf-font-awesome ttf-jetbrains-mono-nerd)

dotfiles_packages=(
    alacritty
    awww
    bc
    brightnessctl
    cliphist
    curl
    fzf
    grim
    gsettings-desktop-schemas
    gvfs
    gvfs-mtp
    hyprpolkitagent
    hyprsunset
    imagemagick
    jq
    kitty
    kvantum
    libnotify
    lm_sensors
    nano
    network-manager-applet
    pacman-contrib
    pamixer
    pavucontrol
    playerctl
    qt5ct
    qt6ct
    qt6-svg
    rofi
    rofi-calc
    rsync
    slurp
    swappy
    swaync
    unzip
    wallust
    waybar
    wiremix
    wl-clipboard
    wlogout
    wtype
    xdg-user-dirs
    xdg-utils
    yad
)

# Utilities behind secondary Waybar actions and desktop tools.
optional_dotfiles_packages=(btop cava fastfetch gnome-system-monitor nwg-displays nwg-look nvtop)

desktop_repo_packages=(
    amberol
    baobab
    blender
    calibre
    dosbox
    element-desktop
    fs-uae
    fs-uae-launcher
    gimp
    htop
    kdeconnect
    luciole
    mc
    micro
    okular
    proton-vpn-gtk-app
    qflipper
    remmina
    steam
    virtualbox
    vivaldi
    vlc
    wine
    winetricks
    wiremix
    yazi
)

desktop_aur_packages=(
    alacritty-graphics
    joplin
    joplin-desktop
    novelwriter
    stably-orca-bin
    typora
    visual-studio-code-bin
    xmind
)
