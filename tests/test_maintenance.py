"""Exercise the bootstraps, update paths, and uninstaller with local Git and temporary homes."""

import fcntl
import os
from pathlib import Path
import subprocess
import sys
import tempfile


ARCH = Path(__file__).resolve().parents[1]
ARCH_URL = "https://github.com/JohnnyEn/Arch-Hyprland.git"
DOTS_URL = "https://github.com/JohnnyEn/Hyprland-Dots.git"

COMMANDS = r"""#!/bin/bash
case "${0##*/}" in
    kitty)
        [[ "$1" == -e ]] || exit 98
        shift
        exec "$@"
        ;;
    notify-send)
        [[ " $* " != *" --wait "* ]] || echo update
        ;;
    whiptail)
        case "$*" in
            " --title"*) exit 95 ;;
            *"Select Packages to Uninstall"*) printf '%s\n' "$SELECT_PACKAGES" >&2 ;;
            *"Select Configurations to Archive"*) printf '%s\n' "$SELECT_CONFIGS" >&2 ;;
            *"Confirm uninstall"*) [[ "$DECLINE_UNINSTALL" != 1 ]] || exit 1 ;;
        esac
        ;;
    pacman)
        [[ "$1" == -Q ]] || exit 97
        ;;
    sudo)
        [[ "$1" == pacman && "$2" == -R && "$3" == -- ]] || exit 96
        printf '%s\n' "$*" >>"$HOME/package-removal"
        [[ "$FAIL_REMOVAL" != 1 ]] || exit 44
        ;;
esac
exit 0
"""


def main(dots):
    if os.getuid() == 0:
        raise SystemExit("Run the maintenance fixtures as a regular user.")

    with tempfile.TemporaryDirectory(prefix="hyprland-maintenance-test-") as directory:
        root = Path(directory)
        fake_bin = root / "bin"
        fake_bin.mkdir()
        stub = fake_bin / "command-stub"
        stub.write_text(COMMANDS)
        stub.chmod(0o755)
        for name in ("kitty", "notify-send", "whiptail", "pacman", "sudo", "tput"):
            (fake_bin / name).symlink_to(stub.name)

        startup = root / "fixture-startup.sh"
        startup.write_text(
            'source() {\n'
            '    if [[ "$1" = /etc/os-release ]]; then\n'
            '        NAME=EndeavourOS ID=endeavouros ID_LIKE=arch VERSION_ID=rolling\n'
            '    else\n'
            '        builtin source "$@"\n'
            '    fi\n'
            '}\n'
        )
        arch_mirror = root / "arch-mirror"
        dots_mirror = root / "dots-mirror"
        tmp = root / "tmp"
        tmp.mkdir()

        def fixture_env(home, **extra):
            return os.environ | {
                "HOME": str(home),
                "TMPDIR": str(tmp),
                "XDG_STATE_HOME": str(home / ".local/state"),
                "PATH": f"{fake_bin}:{os.environ['PATH']}",
                "BASH_ENV": str(startup),
                "GIT_CONFIG_GLOBAL": "/dev/null",
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_COUNT": "2",
                "GIT_CONFIG_KEY_0": f"url.{arch_mirror.as_uri()}.insteadOf",
                "GIT_CONFIG_VALUE_0": ARCH_URL,
                "GIT_CONFIG_KEY_1": f"url.{dots_mirror.as_uri()}.insteadOf",
                "GIT_CONFIG_VALUE_1": DOTS_URL,
                "GIT_ALLOW_PROTOCOL": "file",
            } | extra

        def git(repo, *args):
            result = subprocess.run(
                ["git", "-c", "user.name=Installer Test", "-c", "user.email=test@localhost", *args],
                cwd=repo, env=fixture_env(root), text=True, capture_output=True, check=True, timeout=20,
            )
            return result.stdout.strip()

        def commit(repo, message):
            git(repo, "add", "-A")
            git(repo, "commit", "-qm", message)
            return git(repo, "rev-parse", "HEAD")

        def invoke(script, home, *, status=0, message="", stdin="", args=(), **extra):
            result = subprocess.run(
                ["bash", script, *args], env=fixture_env(home, **extra), input=stdin,
                text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=30,
            )
            assert result.returncode == status and message in result.stdout, (script, result.returncode, result.stdout)
            assert not list(tmp.iterdir()), list(tmp.iterdir())
            return result.stdout

        arch_mirror.mkdir()
        git(arch_mirror, "init", "--quiet", "--initial-branch=main")
        setup = arch_mirror / "install.sh"
        setup.write_text('printf "first installer\\n" >> "$HOME/installations"\n')
        commit(arch_mirror, "First Arch installer")

        auto_home = root / "auto home"
        auto_home.mkdir()
        legacy = auto_home / "Arch-Hyprland"
        legacy.mkdir()
        (legacy / "install.sh").write_text("exit 79\n")
        invoke(ARCH / "auto-install.sh", auto_home)
        bootstrapped = auto_home / "JohnnyEn-Arch-Hyprland"
        assert git(bootstrapped, "config", "remote.origin.url") == ARCH_URL
        setup.write_text('printf "second installer\\n" >> "$HOME/installations"\n')
        new_arch = commit(arch_mirror, "Update Arch installer")
        git(bootstrapped, "remote", "add", "upstream", "https://github.com/JaKooLit/Arch-Hyprland")
        git(bootstrapped, "config", "branch.main.remote", "upstream")
        invoke(ARCH / "auto-install.sh", auto_home)
        assert git(bootstrapped, "rev-parse", "HEAD") == new_arch
        assert (legacy / "install.sh").read_text() == "exit 79\n"
        assert (auto_home / "installations").read_text().splitlines() == ["first installer", "second installer"]
        git(bootstrapped, "config", "remote.origin.url", "https://github.com/JaKooLit/Arch-Hyprland.git")
        invoke(ARCH / "auto-install.sh", auto_home, status=1, message="Use a JohnnyEn/Arch-Hyprland checkout")
        print("PASS Arch bootstrap follows the fork and protects the legacy checkout")

        distro_home = root / "endeavour home"
        distro_home.mkdir()
        invoke(dots / "Distro-Hyprland.sh", distro_home)
        assert git(distro_home / "JohnnyEn-Arch-Hyprland", "rev-parse", "HEAD") == new_arch
        assert (distro_home / "installations").read_text() == "second installer\n"
        print("PASS EndeavourOS entry point uses the JohnnyEn installer")

        dots_mirror.mkdir()
        git(dots_mirror, "init", "--quiet", "--initial-branch=main")
        git(dots_mirror, "config", "uploadpack.allowFilter", "true")
        (dots_mirror / "scripts").mkdir()
        (dots_mirror / "scripts/lib_update.sh").write_bytes((dots / "scripts/lib_update.sh").read_bytes())
        (dots_mirror / "update-dots.sh").write_bytes((dots / "update-dots.sh").read_bytes())
        (dots_mirror / ".gitignore").write_text("/Copy-Logs/\n")
        copy = dots_mirror / "copy.sh"
        copy.write_text(
            '[[ "$*" == "--upgrade --no-repo-update" ]] || exit 91\n'
            'printf "copied %s\\n" "$HYPRLAND_DOTS_REVISION" >>"$HYPRLAND_DOTS_LOG"\n'
            '[[ "$FAIL_COPY" != 1 ]] || exit 45\n'
            'printf "%s\\n" "$HYPRLAND_DOTS_REVISION" > "$HOME/.config/hypr/.dotfiles-revision"\n'
        )
        initial = commit(dots_mirror, "First dotfiles profile")
        checkout = root / "dotfiles checkout"
        git(root, "clone", "--quiet", DOTS_URL, checkout)
        git(checkout, "remote", "add", "upstream", "https://github.com/JaKooLit/Hyprland-Dots")
        git(checkout, "config", "branch.main.remote", "upstream")
        (dots_mirror / "second").write_text("Second profile\n")
        next_revision = commit(dots_mirror, "Second dotfiles profile")
        invoke(checkout / "update-dots.sh", root, stdin="y\n", message="Run ./copy.sh --upgrade")
        assert git(checkout, "rev-parse", "HEAD") == next_revision
        (checkout / "second").write_text("Local edit\n")
        invoke(checkout / "update-dots.sh", root, status=1, stdin="y\n", message="Commit or set aside your local changes")
        assert (checkout / "second").read_text() == "Local edit\n"
        assert git(checkout, "stash", "list") == ""
        print("PASS repository updater uses the fork and preserves local changes")

        desktop_home = root / "desktop home"
        installed = desktop_home / ".config/hypr/.dotfiles-revision"
        installed.parent.mkdir(parents=True)
        updater = dots / "config/hypr/scripts/KooLsDotsUpdate.sh"
        assert updater.read_bytes() == (dots / "scripts/KooLsDotsUpdate.sh").read_bytes()
        installed.write_text(initial + "\n")
        invoke(updater, desktop_home, status=45, message="The update failed", FAIL_COPY="1")
        assert installed.read_text().strip() == initial
        durable_logs = desktop_home / ".local/state/hyprland-dots"
        assert len(list(durable_logs.glob("update-*.log"))) == 1
        invoke(updater, desktop_home, message="Update applied")
        assert installed.read_text().strip() == next_revision
        invoke(updater, desktop_home, message="The installed revision is current.")
        invoke(updater, desktop_home, status=1, message="has no fast-forward update", args=("--apply", initial))
        assert installed.read_text().strip() == next_revision
        print("PASS desktop updater preserves its log, applies a fork update, and refuses downgrade")

        uninstall_home = root / "uninstall home"
        config = uninstall_home / ".config"
        config.mkdir(parents=True)
        for name in ("hypr", "hypr-backup-back-up_0102_0304", "hypr-backup-back-up_20261213_021500-aBc123", "hypr-other"):
            (config / name).mkdir()
            (config / name / "keep").write_text(name)
        external = uninstall_home / "external"
        external.mkdir()
        (external / "keep").write_text("External Waybar profile")
        (config / "waybar").symlink_to("../external")

        uninstall = ARCH / "uninstall.sh"
        configs = '"hypr" "waybar"'
        invoke(uninstall, uninstall_home, SELECT_CONFIGS=configs, DECLINE_UNINSTALL="1")
        assert (config / "hypr").is_dir() and not list(config.glob("hyprland-uninstall-*"))
        invoke(uninstall, uninstall_home, status=1, message="Unknown configuration", SELECT_CONFIGS='"../external"')
        with (config / ".hyprland-dots-copy.lock").open("a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            invoke(uninstall, uninstall_home, status=1, message="Another Hyprland configuration operation", SELECT_CONFIGS=configs)
        invoke(uninstall, uninstall_home, status=44, FAIL_REMOVAL="1", SELECT_PACKAGES='"rofi"', SELECT_CONFIGS=configs)
        assert (config / "hypr").is_dir() and not list(config.glob("hyprland-uninstall-*"))
        assert (uninstall_home / "package-removal").read_text() == "pacman -R -- rofi\n"

        invoke(uninstall, uninstall_home, SELECT_CONFIGS=configs, message="Archived hypr")
        (archive,) = config.glob("hyprland-uninstall-*")
        assert not (config / "hypr").exists() and not (config / "waybar").is_symlink()
        assert (archive / "hypr/keep").read_text() == "hypr"
        assert os.readlink(archive / "waybar") == "../external"
        assert (external / "keep").read_text() == "External Waybar profile"
        for name in ("hypr-backup-back-up_0102_0304", "hypr-backup-back-up_20261213_021500-aBc123", "hypr-other"):
            assert (config / name / "keep").read_text() == name
        assert (uninstall_home / "package-removal").read_text() == "pacman -R -- rofi\n"
        print("PASS uninstall archives exact paths and preserves existing backups and symlink targets")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Run python3 tests/test_maintenance.py /path/to/Hyprland-Dots.")
    main(Path(sys.argv[1]).resolve())
