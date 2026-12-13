# Install and recover the JohnnyEn desktop

## Save the system and user configuration

Before a clean install or a system upgrade, take a system snapshot with the
tool used on this machine, such as Snapper or Timeshift. Check how that tool
restores the root filesystem and boot files on your setup. Keep a separate
backup of your user configuration and any personal files you need.

Set `backup_dir` to a directory on your backup drive. Save the package inventory
and configuration while the system works.

`@sh
backup_dir="/path/to/backup-drive/hyprland-backup"
mkdir -p "$backup_dir"
pacman -Q > "$backup_dir/package-versions.txt"
pacman -Qqen > "$backup_dir/explicit-repository-packages.txt"
pacman -Qqem > "$backup_dir/explicit-foreign-packages.txt"
pacman -Qqm > "$backup_dir/all-foreign-packages.txt"
rsync -a -- "$HOME/.config/" "$backup_dir/user-config/"
`@

The foreign package lists can contain AUR and locally built packages. Save
any custom package recipes or binaries you need to reinstall. Record the
installer commit, the deployed dotfiles revision, and the installed Hyprland
version. Keep the corresponding logs with the backup.

`@sh
git rev-parse HEAD
cat "$HOME/.config/hypr/.dotfiles-revision"
Hyprland --version
`@

## Restore one configuration

Log out of Hyprland and switch to a TTY. If only one application configuration
needs recovery, restore that directory on its own. Installer backups use names
such as `~/.config/hypr-backup-back-up_20261213_021500-aBc123`. Older names
with just a month, day, hour and minute are also valid. The uninstall tool
archives selected paths inside `~/.config/hyprland-uninstall-*`.

Choose the actual backup directory for the application. This example saves
the active Hyprland configuration before copying the chosen backup. Apply
the same process to Waybar or Rofi by changing the paths consistently.

`@sh
(
    set -e
    backup="$HOME/.config/hypr-backup-back-up_20261213_021500-aBc123"
    target="$HOME/.config/hypr"
    test -d "$backup"
    if [ -e "$target" ] || [ -L "$target" ]; then
        saved=$(mktemp -d "$HOME/.config/hypr-before-restore-XXXXXXXX")
        mv -T -- "$target" "$saved/hypr"
        printf 'Previous configuration saved at %s/hypr\n' "$saved"
    fi
    mkdir -- "$target"
    rsync -a -- "$backup/" "$target/"
)
`@

To restore an archived symbolic link itself, put the link back in its original
location so a relative target resolves as before. For older Hyprlang
configurations, use the matching Hyprland build for a full rollback, or
[transfer those settings into Lua](https://github.com/JohnnyEn/Hyprland-Dots#johnnyen-lua-profile).

## Recover a failed system upgrade or reinstall

If package or driver changes caused the failure, restore the system snapshot
or reinstall from a working Arch or EndeavourOS environment. Reinstall the
needed explicit repository packages first, then rebuild the foreign
packages. Restore the selected user configuration once the system can log in.
For the MX330 driver, use the [separate 580xx recovery procedure](nvidia-mx330.md).

For a clean desktop install, clone the JohnnyEn installer at the recorded
commit and select the JohnnyEn Lua profile at the menu. The installer will
fetch its pinned dotfiles revision. The installer and the copy logs record
the revisions used. The package check logs the installed Hyprland version.

`@sh
git clone https://github.com/JohnnyEn/Arch-Hyprland.git ~/JohnnyEn-Arch-Hyprland
cd ~/JohnnyEn-Arch-Hyprland
read -r -p "Recorded installer commit " installer_commit
git checkout --detach "$installer_commit" && ./install.sh
`@

The Git commits reproduce the installer and dotfiles. Arch is a rolling
distribution, so the same commits can install newer packages from the active
repositories. Use the system snapshot or your package backup when recovery
requires the previous package versions.

After the first login, check `hyprctl configerrors` and try Waybar, the Rofi
launcher, the wallpaper, sound, and a portal action such as screen sharing.
