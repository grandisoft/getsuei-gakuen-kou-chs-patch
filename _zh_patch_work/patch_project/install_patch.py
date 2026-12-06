"""Install the translated files into the game directory, with backups."""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")

DEFAULT_GAME = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"


def install(game_dir):
    game_dir = os.path.abspath(game_dir)
    if not os.path.isfile(os.path.join(game_dir, "Getsuei.exe")):
        raise SystemExit("Not a valid game directory: " + game_dir)
    backup_root = os.path.join(game_dir, "_zh_patch_backup")
    count = 0
    for dirpath, _, filenames in os.walk(OUT):
        for fn in filenames:
            if fn.endswith(".csv"):
                continue
            src = os.path.join(dirpath, fn)
            rel = os.path.relpath(src, OUT)
            dst = os.path.join(game_dir, rel)
            bak = os.path.join(backup_root, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            os.makedirs(os.path.dirname(bak), exist_ok=True)
            if not os.path.exists(bak):
                shutil.copy2(dst, bak)
            shutil.copy2(src, dst)
            count += 1
    print("Installed", count, "files into", game_dir)
    print("Originals backed up to", backup_root)


if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_GAME
    install(target)
