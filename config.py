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
        "yay -S --needed brave-bin zed-bin universal-android-debloater-bin "
        "eww-git visual-studio-code-bin"
    )


def config_wayland() -> None:
    theme_input = input(
        "For Tokyo Night:1 | For Gruvbox:2 | Default is Tokyo Night\n"
    ).strip()
    themes = {
        "1": "tokyo_night",
        "2": "gruvbox",
    }
    theme = themes.get(theme_input, "tokyo_night")

    home = os.path.expanduser("~")
    os.makedirs(f"{home}/.local/share/fonts", exist_ok=True)
    os.makedirs(f"{home}/.config", exist_ok=True)
    os.makedirs(f"{home}/.cache", exist_ok=True)

    run(f"cp -r global/fonts/* {home}/.local/share/fonts/")
    for sub in ("sway", "waybar", "mako", "foot", "rofi", "wofi", "walls", "custom_scripts", "lf"):
        run(f"cp -r wayland/{sub} {home}/.config/")
    run(f"cp -r wayland/themes/{theme}/* {home}/.config/")
    run(f"cp -r global/btop {home}/.config/")

    wall_file = f"{home}/.config/walls/{'wall.png' if theme == 'gruvbox' else 'tokyo.png'}"
    with open(f"{home}/.cache/wall.txt", "w") as f:
        f.write(wall_file)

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
    run(f"cp -r themes/{theme}/* {home}/.config/")

    rasi_path = f"themes/{theme}/{theme}.rasi"
    if os.path.exists(rasi_path):
        run(f"cp {rasi_path} {home}/")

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
        "For Wayland (Sway - Main):1 | For Shell:2 | For Pywal:3 | For X11 Themes:4 | For Yay/AUR:5\n"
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
    else:
        print("Please enter correct option")
