import os
import subprocess


def run(cmd: str) -> int:
    return subprocess.run(cmd, shell=True).returncode


def setup_chaotic_aur() -> None:
    run("pacman-key --recv-key 3056513887B78AEB --keyserver keyserver.ubuntu.com")
    run("pacman-key --lsign-key 3056513887B78AEB")
    run(
        "pacman -U --noconfirm "
        "'https://cdn-mirror.chaotic.cx/chaotic-aur/chaotic-keyring.pkg.tar.zst' "
        "'https://cdn-mirror.chaotic.cx/chaotic-aur/chaotic-mirrorlist.pkg.tar.zst'"
    )


# Programs
def install() -> None:
    setup_chaotic_aur()
    run("cp global/pacman.conf /etc/pacman.conf")
    run("pacman -S --needed artix-archlinux-support")
    run("pacman-key --populate archlinux")
    run(
        "pacman -Syu --needed "
        # Runit services & system
        "acpid-runit alsa-utils-runit bluez-runit cronie-runit elogind-runit "
        "greetd greetd-runit greetd-tuigreet networkmanager-runit zramen zramen-runit "
        "tlp base-devel git "
        # Wayland / Sway + X11 fallback
        "sway swaybg swayidle swaylock waybar mako wofi rofi satty wl-clipboard "
        "wlsunset xdg-desktop-portal-wlr nwg-look brightnessctl foot "
        "alacritty bspwm polybar sxhkd feh flameshot "
        # Audio (PipeWire)
        "pipewire-pulse pipewire-alsa pipewire-jack pamixer wiremix "
        # Shell & CLI tools
        "fish neovim tmux btop fastfetch bat eza fd ripgrep lazygit fzf uv "
        "trash-cli jq tree-sitter-cli python-pip python-pywal "
        # Apps & utilities
        "firefox telegram-desktop pcmanfm mpv blueman bluez-utils gvfs-mtp "
        "mtpfs simple-mtpfs lxappearance unrar unzip 7zip nodejs npm qbittorrent "
        "ffmpeg ffmpegthumbnailer "
        # Fonts
        "noto-fonts noto-fonts-emoji ttf-jetbrains-mono ttf-jetbrains-mono-nerd "
        "ttf-iosevkaterm-nerd ttf-font-awesome ttf-liberation ttf-montserrat"
    )

    configure_greetd()
    for svc in ("acpid", "bluetoothd", "cronie", "greetd", "NetworkManager", "zramen"):
        sv_path = f"/etc/runit/sv/{svc}"
        if os.path.exists(sv_path):
            run(f"ln -sf {sv_path} /run/runit/service/")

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


# Swap memory (optional if not using zramen)
def create_swap() -> None:
    run("swapon -s")
    run("swapoff -a")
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

    # Add resume hook to mkinitcpio.conf
    with open("/etc/mkinitcpio.conf", "r") as f:
        mkinit = f.read()
    if "resume" not in mkinit:
        mkinit = mkinit.replace("filesystems", "resume filesystems", 1)
        with open("/etc/mkinitcpio.conf", "w") as f:
            f.write(mkinit)
        run("mkinitcpio -P")

    # Add resume kernel parameters to GRUB
    with open("/etc/default/grub", "r") as f:
        grub = f.read()
    if "resume=" not in grub:
        lines = []
        for line in grub.splitlines():
            if line.startswith("GRUB_CMDLINE_LINUX_DEFAULT="):
                val = line.split("=", 1)[1].strip().strip('"')
                line = f'GRUB_CMDLINE_LINUX_DEFAULT="{val} resume=UUID={uuid} resume_offset={offset}"'
            lines.append(line)
        with open("/etc/default/grub", "w") as f:
            f.write("\n".join(lines) + "\n")
        run("grub-mkconfig -o /boot/grub/grub.cfg")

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
