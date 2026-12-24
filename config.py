import os
import subprocess

WALLPAPERS = {
    "nord": "https://github.com/midnitefox/Nord-Theme-Ports-and-Assets",
    "gruvbox": "https://gitlab.com/exorcist365/wallpapers/",
    "dracula": "https://github.com/dracula/wallpaper/",
    "catppuccin": "https://github.com/catppuccin/wallpapers",
    "rose_pine": "https://github.com/rose-pine/wallpapers",
    "ayu": "https://github.com/catppuccin/wallpapers",
}


def run(cmd: str) -> int:
    return subprocess.run(cmd, shell=True).returncode


def setup_pywal() -> None:
    home = os.path.expanduser("~")
    os.makedirs(f"{home}/.config", exist_ok=True)
    os.makedirs(f"{home}/.local/share/fonts", exist_ok=True)
    os.makedirs(f"{home}/Pictures/wallpapers", exist_ok=True)

    run(f"cp -r pywal/* {home}/.config/")
    run(f"cp -r global/fonts/* {home}/.local/share/fonts/")
    run(f"cp -r global/flameshot {home}/.config/")
    run("pip install --user --break-system-packages fake-useragent colorama requests")

    subreddits = input(
        "Enter subreddit(s) to download wallpapers from (space-separated, or leave blank to skip): "
    ).strip()
    if subreddits:
        run(f"python3 {home}/.config/custom-scripts/download_wallpaper.py -s {subreddits}")


def install_yay() -> None:
    run("rm -rf /tmp/yay && git clone https://aur.archlinux.org/yay.git /tmp/yay && cd /tmp/yay && makepkg -si")


def aur_packages() -> None:
    run(
        "yay -S --needed antigravity-cli brave-bin zed-bin universal-android-debloater-bin "
        "eww-git visual-studio-code-bin"
    )


def install_dev_tools() -> None:
    print("Installing Rust (rustup), uv, Bun, OpenCode, and Antigravity CLI...")
    run("curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y")
    run("curl -LsSf https://astral.sh/uv/install.sh | sh")
    run("curl -fsSL https://bun.sh/install | bash")
    run("curl -fsSL https://opencode.ai/install | bash")
    run("yay -S --needed antigravity-cli")
    print("Dev tools done (restart shell to load PATH updates)")


def setup_ssh_key() -> None:
    home = os.path.expanduser("~")
    ssh_dir = f"{home}/.ssh"
    os.makedirs(ssh_dir, exist_ok=True)
    os.chmod(ssh_dir, 0o700)

    email = input("Enter your email for the SSH key: ").strip()
    if not email:
        print("Email is required.")
        return

    key_name = input("Key filename [id_ed25519]: ").strip() or "id_ed25519"
    key_path = f"{ssh_dir}/{key_name}"

    if os.path.exists(key_path):
        overwrite = input(f"{key_path} already exists. Overwrite? [y/N]: ").strip().lower()
        if overwrite != "y":
            print("Aborted.")
            return

    run(f'ssh-keygen -t ed25519 -C "{email}" -f "{key_path}"')
    run(f'eval "$(ssh-agent -s)" && ssh-add "{key_path}"')

    pub_path = f"{key_path}.pub"
    if os.path.exists(pub_path):
        pub_key = open(pub_path).read().strip()
        print(f"\nPublic key ({pub_path}):\n{pub_key}\n")
        if run(f'command -v wl-copy >/dev/null && printf "%s" "{pub_key}" | wl-copy') == 0:
            print("Copied public key to Wayland clipboard (wl-copy).")
        elif run(f'command -v xclip >/dev/null && printf "%s" "{pub_key}" | xclip -selection clipboard') == 0:
            print("Copied public key to X11 clipboard (xclip).")


def config_wayland() -> None:
    theme_input = input(
        "Wayland Theme — 1:Monochrome (Default) | 2:Tokyo Night | 3:Gruvbox | 4:Catppuccin Mocha | 5:Dracula | 6:Nord | 7:Rose Pine | 8:Ayu Dark | 9:Everforest | 10:Kanagawa\n"
    ).strip()
    themes = {
        "1": "monochrome",
        "2": "tokyo_night",
        "3": "gruvbox",
        "4": "catppuccin_mocha",
        "5": "dracula",
        "6": "nord",
        "7": "rose_pine",
        "8": "ayu_dark",
        "9": "everforest",
        "10": "kanagawa",
    }
    theme = themes.get(theme_input, "monochrome")

    home = os.path.expanduser("~")
    os.makedirs(f"{home}/.local/share/fonts", exist_ok=True)
    os.makedirs(f"{home}/.config", exist_ok=True)
    os.makedirs(f"{home}/.cache", exist_ok=True)

    run(f"cp -r global/fonts/* {home}/.local/share/fonts/")
    for sub in ("sway", "waybar", "mako", "foot", "rofi", "wofi", "walls", "custom_scripts", "lf"):
        run(f"cp -r wayland/{sub} {home}/.config/")
    run(f"rm -rf {home}/.config/wayland_themes && cp -r wayland/themes {home}/.config/wayland_themes")
    run(f"cp -r global/btop {home}/.config/")
    run(f"cp -r wayland/themes/{theme}/* {home}/.config/")

    qt6ct_conf = f"{home}/.config/qt6ct/qt6ct.conf"
    if os.path.exists(qt6ct_conf):
        with open(qt6ct_conf, "r", encoding="utf-8") as f:
            txt = f.read()
        lines = [
            f"color_scheme_path={home}/.config/qt6ct/colors/theme.conf"
            if line.startswith("color_scheme_path=")
            else line
            for line in txt.splitlines()
        ]
        with open(qt6ct_conf, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

    wall_file = f"{home}/.config/walls/{theme}.png"
    with open(f"{home}/.cache/wall.txt", "w") as f:
        f.write(wall_file)
    with open(f"{home}/.cache/current_theme.txt", "w") as f:
        f.write(theme)

    print(f"Wayland (Sway - {theme}) config done")


def config_system() -> None:
    theme_input = input(
        "For Catppuccin:1 | For Gruvbox:2 | For Nord:3 | For Rose Pine:4 | For Dracula:5 | For Ayu:6 | For Black & White:7 | Default is Ayu\n"
    ).strip()
    themes = {
        "1": "catppuccin",
        "2": "gruvbox",
        "3": "nord",
        "4": "rose_pine",
        "5": "dracula",
        "6": "ayu",
        "7": "bw",
    }
    theme = themes.get(theme_input, "ayu")

    home = os.path.expanduser("~")
    os.makedirs(f"{home}/.local/share/fonts", exist_ok=True)
    os.makedirs(f"{home}/.config", exist_ok=True)
    os.makedirs(f"{home}/Pictures", exist_ok=True)

    run(f"cp -r global/fonts/* {home}/.local/share/fonts/")
    run(f"cp -r global/bspwm {home}/.config/")
    run(f"cp -r global/flameshot {home}/.config/")
    run(f"cp -r global/i3 {home}/.config/")
    run(f"cp -r global/btop {home}/.config/")
    run(f"cp -r wayland/custom_scripts {home}/.config/")
    os.makedirs(f"{home}/.config/walls", exist_ok=True)
    for wall in ("monochrome.png", "lock.png"):
        if os.path.exists(f"wayland/walls/{wall}"):
            run(f"cp wayland/walls/{wall} {home}/.config/walls/{wall}")
    run(f"cp -r themes/{theme}/* {home}/.config/")

    rasi_path = f"themes/{theme}/{theme}.rasi"
    if os.path.exists(rasi_path):
        os.makedirs(f"{home}/.config/rofi/themes", exist_ok=True)
        run(f"cp {rasi_path} {home}/")
        run(f"cp {rasi_path} {home}/.config/rofi/themes/{theme}.rasi")

    wallpaper_url = WALLPAPERS.get(theme)
    if wallpaper_url:
        print("Please wait while we download the wallpaper")
        run(f"git clone {wallpaper_url} {home}/Pictures/wallpapers")

    print("config done")


def shell() -> None:
    home = os.path.expanduser("~")
    zsh_or_fish = input("For zsh:1 | For fish:2\n").strip()

    if zsh_or_fish == "1":
        run(
            'sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)" "" --unattended'
        )
        run(f"cp global/.zshrc {home}/")
        zsh_custom = os.environ.get("ZSH_CUSTOM", f"{home}/.oh-my-zsh/custom")
        plugins = {
            "fast-syntax-highlighting": "https://github.com/zdharma-continuum/fast-syntax-highlighting.git",
            "zsh-autosuggestions": "https://github.com/zsh-users/zsh-autosuggestions.git",
            "zsh-completions": "https://github.com/zsh-users/zsh-completions.git",
        }
        for name, url in plugins.items():
            dest = f"{zsh_custom}/plugins/{name}"
            if not os.path.exists(dest):
                run(f"git clone {url} {dest}")

        print('Please run "sudo pacman -Rns fish" if not using fish')
        print("zsh done")

    elif zsh_or_fish == "2":
        os.makedirs(f"{home}/.config", exist_ok=True)
        run(f"cp -r global/fish {home}/.config/")
        print('Please run "sudo pacman -Rns zsh" if not using zsh')
        print("fish done")

    else:
        print("Please enter correct option")


if __name__ == "__main__":
    user_input = input(
        "1:Wayland (Sway - Main) | 2:Shell | 3:Pywal | 4:X11 Themes | 5:Yay/AUR | 6:Dev Tools (rust/uv/bun/opencode/agy) | 7:SSH Keymaker\n"
    ).strip()

    if user_input == "1":
        config_wayland()
    elif user_input == "2":
        shell()
    elif user_input == "3":
        setup_pywal()
    elif user_input == "4":
        config_system()
    elif user_input == "5":
        install_yay()
        aur_packages()
    elif user_input == "6":
        install_dev_tools()
    elif user_input == "7":
        setup_ssh_key()
    else:
        print("Please enter correct option")
