"""Run with python3 tests/test_installer.py /path/to/Hyprland-Dots as a non-root user."""

import io
import os
from pathlib import Path
import re
import subprocess
import tarfile
import sys
import tempfile
import zipfile


ARCH = Path(__file__).resolve().parents[1]
DOTS_URL = "https://github.com/JohnnyEn/Hyprland-Dots.git"
GTK_URL = "https://github.com/JaKooLit/GTK-themes-icons.git"

FAKE_COMMAND = r"""#!/bin/bash
case "${0##*/}" in
    whiptail)
        [[ " $* " == *" --checklist "* ]] && printf '%s\n' "$INSTALL_OPTIONS" >&2
        ;;
    pacman)
        [[ "$*" != "-Q pulseaudio" && "$1" != "-Qi" &&
           ( -z "$FAIL_PACKAGE" || "$2" != "$FAIL_PACKAGE" ) ]]
        exit $?
        ;;
    yay)
        if [[ "$3" == "$FAIL_PACKAGE" && -n "$FAIL_PACKAGE" ]]; then
            echo "simulated package failure: $3" >&2
            exit 43
        fi
        ;;
    sudo)
        case "$1" in
            pacman|sed|cp) ;;
            *) echo "Unexpected sudo call: $*" >&2; exit 99 ;;
        esac
        ;;
    systemctl)
        case "$1" in
            is-active) exit 1 ;;
            reboot) touch "$HOME/reboot-called" ;;
        esac
        ;;
    hostnamectl) echo "Chassis: desktop" ;;
    lspci) echo "00:02.0 VGA compatible controller: Intel graphics" ;;
    localectl) echo "X11 Layout: cz" ;;
    xdg-user-dir) echo "$HOME/Pictures" ;;
    wallust)
        if [[ "$FAIL_WALLUST" == 1 ]]; then
            echo "simulated wallust failure" >&2
            exit 45
        fi
        ;;
    cp)
        if [[ "$FAIL_COPY" == 1 && "$2" == config/waybar ]]; then
            echo "simulated Waybar copy failure" >&2
            exit 47
        fi
        exec /bin/cp "$@"
        ;;
esac
exit 0
"""


def git(*args, cwd=None):
    return subprocess.check_output(
        ["git", "-c", "user.name=Installer Test", "-c", "user.email=test@localhost", *args],
        cwd=cwd,
        text=True,
    ).strip()


def init_fixture(path, name, contents):
    git("init", "--quiet", path)
    (path / name).write_text(contents)
    git("add", name, cwd=path)
    git("commit", "--quiet", "-m", "Add installer fixture", cwd=path)


def verify(case, result, status, message):
    assert result.returncode == status, (case, result.returncode, result.stdout)
    assert message in result.stdout, (case, result.stdout)
    if status:
        for text in ("Would you like to reboot", "installation completed", "Loaded & Ready"):
            assert text not in result.stdout, (case, result.stdout)
    else:
        assert "Would you like to reboot" in result.stdout, (case, result.stdout)
    print(f"PASS {case}")


def main(dots):
    if os.getuid() == 0:
        raise SystemExit("Run these tests as a non-root user.")

    pin = re.search(
        r'^DOTS_COMMIT="([0-9a-f]{40})"$',
        (ARCH / "install-scripts/dotfiles-main.sh").read_text(),
        re.MULTILINE,
    ).group(1)
    git("cat-file", "-e", f"{pin}^{{commit}}", cwd=dots)

    with tempfile.TemporaryDirectory(prefix="hyprland-installer-test-") as directory:
        root = Path(directory)
        fake_commands = root / "bin"
        fake_commands.mkdir()
        fake_command = fake_commands / "stub"
        fake_command.write_text(FAKE_COMMAND)
        fake_command.chmod(0o755)
        for name in (
            "whiptail", "pacman", "yay", "sudo", "systemctl", "hostnamectl", "lspci",
            "localectl", "xdg-user-dir", "xdg-user-dirs-update", "wallust", "cp",
            "clear", "tput", "sleep",
        ):
            (fake_commands / name).symlink_to(fake_command.name)

        dots_remote = root / "dots-remote"
        git("clone", "--quiet", "--shared", dots, dots_remote)
        git("checkout", "--quiet", "--detach", pin, cwd=dots_remote)
        (dots_remote / "copy.sh").write_text("exit 79\n")
        git("add", "copy.sh", cwd=dots_remote)
        git("commit", "--quiet", "-m", "Simulate a newer remote revision", cwd=dots_remote)
        git("config", "uploadpack.allowReachableSHA1InWant", "true", cwd=dots_remote)

        local_dots = root / "local checkout"
        init_fixture(local_dots, "copy.sh", "exit 78\n")
        (local_dots / "copy.sh").write_text(
            '[[ ! -e .git ]] || exit 75\n'
            'grep -Fx "untracked contents" local.txt || exit 77\n'
            'printf "temporary edit\\n" > local.txt\n'
            'exit "${FAIL_LOCAL_COPY:-0}"\n'
        )
        (local_dots / "local.txt").write_text("untracked contents\n")
        (local_dots / "subdirectory").mkdir()
        (local_dots / "subdirectory" / "copy.sh").write_text("exit 76\n")
        local_status = git("status", "--porcelain", cwd=local_dots)

        gtk_remote = root / "gtk-remote"
        git("init", "--quiet", gtk_remote)
        (gtk_remote / "theme").mkdir()
        (gtk_remote / "icon").mkdir()
        with tarfile.open(gtk_remote / "theme/test.tar.gz", "w:gz") as archive:
            contents = b"theme archive contents"
            entry = tarfile.TarInfo("test-theme/index.theme")
            entry.size = len(contents)
            archive.addfile(entry, io.BytesIO(contents))
        with zipfile.ZipFile(gtk_remote / "icon/test.zip", "w") as archive:
            archive.writestr("test-icon/index.theme", "icon archive contents")
        git("add", "theme", "icon", cwd=gtk_remote)
        git("commit", "--quiet", "-m", "Add GTK archives", cwd=gtk_remote)

        broken_gtk = root / "broken-gtk"
        git("clone", "--quiet", "--local", gtk_remote, broken_gtk)
        (broken_gtk / "theme/test.tar.gz").write_text("invalid archive")
        git("add", "theme/test.tar.gz", cwd=broken_gtk)
        git("commit", "--quiet", "-m", "Add a broken archive", cwd=broken_gtk)

        missing = root / "missing"
        answers = "1\n"
        if re.search(r"^(ID_LIKE|ID)=.*(debian|ubuntu)", Path("/etc/os-release").read_text(), re.M | re.I):
            answers += "y\n"
        answers += "y\n2\nn\n"
        if Path("/usr/share/sddm/themes/simple_sddm_2").is_dir():
            answers += "n\n"
        answers += "n\nn\n"

        def run(case, *, local=None, remote=dots_remote, gtk=None, stdin="n\n", **extra):
            case_dir = root / case
            case_dir.mkdir()
            install_repo = case_dir / "Arch-Hyprland"
            git("clone", "--quiet", "--local", ARCH, install_repo)
            for name in ("Hyprland-Dots", "GTK-themes-icons"):
                assert not (install_repo / name).exists()
                (install_repo / name).mkdir()
                (install_repo / name / "keep.txt").write_text("existing checkout contents\n")
            home = case_dir / "user home"
            home.mkdir()
            temporary = case_dir / "tmp"
            temporary.mkdir()
            env = os.environ | {
                "HOME": str(home),
                "TMPDIR": str(temporary),
                "XDG_CONFIG_HOME": str(home / ".config"),
                "PATH": f"{fake_commands}:{os.environ['PATH']}",
                "COPY_TUI_BACKEND": "basic",
                "HYPRLAND_DOTS_DIR": str(local) if local is not None else "",
                "INSTALL_OPTIONS": '"gtk_themes" "dots"' if gtk is not None else '"dots"',
                "GIT_CONFIG_NOSYSTEM": "1",
                "GIT_CONFIG_GLOBAL": "/dev/null",
                "GIT_ALLOW_PROTOCOL": "file",
                "GIT_CONFIG_COUNT": "2",
                "GIT_CONFIG_KEY_0": f"url.{remote.as_uri()}.insteadOf",
                "GIT_CONFIG_VALUE_0": DOTS_URL,
                "GIT_CONFIG_KEY_1": f"url.{(gtk or missing).as_uri()}.insteadOf",
                "GIT_CONFIG_VALUE_1": GTK_URL,
            } | extra
            result = subprocess.run(
                ["./install.sh"], cwd=install_repo, env=env, input=stdin,
                stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                timeout=45, start_new_session=True,
            )
            logs = "\n".join(log.read_text() for log in (install_repo / "Install-Logs").glob("*.log"))
            for name in ("Hyprland-Dots", "GTK-themes-icons"):
                assert (install_repo / name / "keep.txt").read_text() == "existing checkout contents\n"
            assert not list(temporary.iterdir()), (case, list(temporary.iterdir()))
            assert not (home / "reboot-called").exists(), (case, result.stdout)
            return result, logs, home

        result, logs, home = run("pinned-copy-and-gtk", stdin=answers, gtk=gtk_remote)
        verify("pinned-copy-and-gtk", result, 0, "Loaded & Ready")
        assert pin in logs and (home / ".config/hypr/hyprland.lua").is_file()
        assert (home / ".themes/test-theme/index.theme").read_text() == "theme archive contents"
        assert (home / ".icons/test-icon/index.theme").read_text() == "icon archive contents"
        assert "4) Update" not in result.stdout

        result, logs, _ = run("wallust-failure", stdin=answers, FAIL_WALLUST="1")
        verify("wallust-failure", result, 45, "Required step dotfiles-main.sh failed")
        assert "simulated wallust failure" in logs

        result, logs, _ = run("copy-io-failure", stdin=answers, FAIL_COPY="1")
        verify("copy-io-failure", result, 47, "Required step dotfiles-main.sh failed")
        assert "simulated Waybar copy failure" in logs

        result, logs, _ = run("required-package-failure", FAIL_PACKAGE="wallust")
        verify("required-package-failure", result, 43, "Required step 01-hypr-pkgs.sh failed")
        assert "simulated package failure: wallust" in logs

        result, _, _ = run("optional-package-and-gtk-failure", local=local_dots, gtk=missing, FAIL_PACKAGE="joplin-desktop")
        verify("optional-package-and-gtk-failure", result, 0, "Optional step gtk_themes.sh failed")
        assert "Optional package joplin-desktop could not be installed" in result.stdout

        result, logs, _ = run("gtk-extraction-failure", local=local_dots, gtk=broken_gtk)
        verify("gtk-extraction-failure", result, 0, "Optional step gtk_themes.sh failed")
        assert "Could not extract GTK theme test.tar.gz" in logs
        assert "Extracted GTK themes and icons" not in result.stdout

        result, _, _ = run("unreachable-remote", remote=missing)
        verify("unreachable-remote", result, 1, "Could not fetch Hyprland-Dots commit")

        empty = root / "empty checkout"
        git("init", "--quiet", empty)
        for name, checkout, message in (
            ("missing-local-checkout", missing, "Cannot open local Hyprland-Dots checkout"),
            ("empty-local-checkout", empty, "Expected a Hyprland-Dots checkout root"),
            ("nested-local-checkout", local_dots / "subdirectory", "Expected a Hyprland-Dots checkout root"),
        ):
            result, _, _ = run(name, local=checkout)
            verify(name, result, 1, message)

        result, _, _ = run("local-working-tree", local=local_dots)
        verify("local-working-tree", result, 0, "untracked contents")
        result, _, _ = run("copy-script-failure", local=local_dots, FAIL_LOCAL_COPY="49")
        verify("copy-script-failure", result, 49, "Required step dotfiles-main.sh failed")
        assert git("status", "--porcelain", cwd=local_dots) == local_status
        assert (local_dots / "local.txt").read_text() == "untracked contents\n"


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(Path(sys.argv[1]).resolve())
