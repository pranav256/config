import os
import subprocess


def run(cmd: str) -> int:
    return subprocess.run(cmd, shell=True).returncode


# Programs
def install() -> None:
    run(
        "dnf install -y "
        "https://mirrors.rpmfusion.org/free/fedora/rpmfusion-free-release-$(rpm -E %fedora).noarch.rpm "
        "https://mirrors.rpmfusion.org/nonfree/fedora/rpmfusion-nonfree-release-$(rpm -E %fedora).noarch.rpm"
    )
    run("dnf copr enable -y mineiro/satty")
    run("dnf copr enable -y atim/lazygit")
    run(
        "dnf install -y --skip-unavailable "
        # Wayland / Sway
        "sway swaybg swayidle swaylock waybar mako wofi rofi-wayland greetd tuigreet "
        "grim slurp satty wl-clipboard wlsunset brightnessctl "
        "xdg-desktop-portal-wlr nwg-look foot "
        # Audio (PipeWire)
        "pipewire pamixer wiremix "
        # Shell & CLI tools
        "fish neovim tmux btop fastfetch bat eza fd-find ripgrep lazygit "
        "fzf uv jq python3-pip git "
        # Apps & utilities
        "firefox pcmanfm mpv zathura zathura-pdf-poppler qt6ct "
        "bluez blueman tlp unzip p7zip ffmpeg "
        # Fonts & Icons
        "papirus-icon-theme jetbrains-mono-fonts-all google-noto-sans-fonts google-noto-emoji-fonts"
    )
    configure_greetd()
    run("systemctl enable --now bluetooth tlp greetd")
    print("Programs done")


def configure_greetd() -> None:
    os.makedirs("/etc/greetd", exist_ok=True)
    with open("/etc/greetd/config.toml", "w") as f:
        f.write(
            '[terminal]\n'
            'vt = 2\n\n'
            '[default_session]\n'
            'command = "tuigreet --time --remember --theme \'border=cyan;text=white;prompt=cyan;time=white;action=cyan;button=cyan;container=black;input=white\' --cmd \'dbus-run-session sway\'"\n'
            'user = "greeter"\n'
        )
    print("greetd configured")


def edit_fstab() -> None:
    for mount_point in ("/code", "/films", "/misc"):
        os.makedirs(mount_point, exist_ok=True)

    entries = [
        "UUID=09623b5a-e8e9-4741-91ed-7be4cb21d51a /films ext4 defaults,noatime 0 1",
        "UUID=ae9107a9-8577-46f4-8d24-049005d88bed /misc ext4 defaults,noatime 0 1",
        "UUID=651cd300-434e-4e80-80fa-9e964a330c8b /code ext4 defaults,noatime 0 1",
    ]
    with open("/etc/fstab", "r+") as fstab:
        existing = fstab.read()
        for entry in entries:
            uuid = entry.split()[0]
            if uuid not in existing:
                fstab.write(f"\n{entry}\n")

    run("mount -a")
    print("fstab done")


# Swap memory (needed for hibernation; Fedora includes zram0 by default)
def create_swap() -> None:
    run("swapon -s")
    run("dd if=/dev/zero of=/swapfile bs=1M count=4096")
    run("mkswap /swapfile")
    run("chmod 600 /swapfile")
    run("swapon /swapfile")

    swap_entry = "/swapfile none swap defaults 0 0"
    with open("/etc/fstab", "r+") as fstab:
        if "/swapfile" not in fstab.read():
            fstab.write(f"\n{swap_entry}\n")

    run("mount -a")
    print("Swap memory Done")


def configure_hibernation() -> None:
    if not os.path.exists("/swapfile"):
        print("No /swapfile found. Run create_swap() first.")
        return

    uuid = subprocess.check_output(["findmnt", "-no", "UUID", "/"], text=True).strip()
    offset_out = subprocess.check_output(["filefrag", "-v", "/swapfile"], text=True).splitlines()
    offset = offset_out[3].split()[3].rstrip(".")

    os.makedirs("/etc/dracut.conf.d", exist_ok=True)
    with open("/etc/dracut.conf.d/resume.conf", "w") as f:
        f.write('add_dracutmodules+=" resume "\n')
    run("dracut --force")
    run(f'grubby --update-kernel=ALL --args="resume=UUID={uuid} resume_offset={offset}"')
    print("Hibernation configured (reboot to activate resume)")


if __name__ == "__main__":
    user_input = input(
        "For Installing:1 | For Edit fstab:2 | For Create Swap:3 | For Everything:4 | For greetd:5 | For Hibernation:6\n"
    ).strip()

    if user_input == "1":
        install()
    elif user_input == "2":
        edit_fstab()
    elif user_input == "3":
        create_swap()
    elif user_input == "4":
        install()
        edit_fstab()
        create_swap()
        configure_hibernation()
    elif user_input == "5":
        configure_greetd()
    elif user_input == "6":
        configure_hibernation()
    else:
        print("Wrong input")
