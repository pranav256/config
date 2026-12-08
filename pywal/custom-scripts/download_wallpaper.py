import argparse
import os
import re
import sys

import colorama
import requests
from fake_useragent import UserAgent


def get_valid_filename(s: str) -> str:
    """Strip special characters and replace spaces with underscores, max 200 chars."""
    s = str(s).strip().replace(" ", "_")
    return re.sub(r"[^\w.]", "", s)[:200]


def erase_previous_line() -> None:
    sys.stdout.write("\033[F")
    sys.stdout.write("\033[K")


def get_pictures_from_subreddit(data: list, subreddit: str, headers: dict) -> None:
    for i, item in enumerate(data):
        current_post = item["data"]
        image_url = current_post["url"]
        if ".png" in image_url:
            extension = ".png"
        elif ".jpg" in image_url or ".jpeg" in image_url:
            extension = ".jpeg"
        elif "imgur" in image_url:
            image_url += ".jpeg"
            extension = ".jpeg"
        else:
            continue

        erase_previous_line()
        print(f"downloading pictures from r/{subreddit}.. {(i * 100) // len(data)}%")

        try:
            image = requests.get(
                image_url, headers=headers, allow_redirects=False, timeout=15
            )
            if image.status_code == 200:
                out_path = os.path.join(
                    subreddit, get_valid_filename(current_post["title"]) + extension
                )
                with open(out_path, mode="bx") as output_filehandle:
                    output_filehandle.write(image.content)
        except Exception:
            pass


def move_wallpaper(subreddit: str) -> None:
    dest = os.path.expanduser("~/Pictures/wallpapers")
    os.makedirs(dest, exist_ok=True)
    os.system(f'mv "{subreddit}"/* "{dest}/"')
    os.rmdir(subreddit)


def main() -> None:
    colorama.init()
    ua = UserAgent()
    parser = argparse.ArgumentParser(
        description="Fetch images from a subreddit (eg: python3 download_wallpaper.py -s itookapicture CozyPlaces -n 100 -t all)"
    )
    parser.add_argument(
        "-s",
        "--subreddit",
        nargs="+",
        type=str,
        metavar="",
        required=True,
        help="Exact name of the subreddits you want to grab pictures",
    )
    parser.add_argument(
        "-n",
        "--number",
        type=int,
        metavar="",
        default=50,
        help="Optionally specify number of images to be downloaded (default=50)",
    )
    parser.add_argument(
        "-t",
        "--top",
        type=str,
        metavar="",
        choices=["day", "week", "month", "year", "all"],
        default="week",
        help="Optionally specify whether top posts of [day, week, month, year or all] (default=week)",
    )
    args = parser.parse_args()

    for sub in args.subreddit:
        print(f"Connecting to r/{sub}")
        url = (
            f"https://www.reddit.com/r/{sub}/top/.json?sort=top"
            f"&t={args.top}&limit={args.number}"
        )
        headers = {"User-Agent": ua.random}
        response = requests.get(url, headers=headers, timeout=15)

        if not response.ok:
            print("Error: check the name of the subreddit", response.status_code)
            sys.exit(1)

        os.makedirs(sub, exist_ok=True)
        erase_previous_line()
        print(f"downloading pictures from r/{sub}..")

        data = response.json()["data"]["children"]
        get_pictures_from_subreddit(data, sub, headers)
        erase_previous_line()
        print(f"Downloaded pictures from r/{sub}")
        move_wallpaper(sub)


if __name__ == "__main__":
    main()
