"""Restore the game's story text files (and optionally UI text) to the original Japanese.

Backups live in <game>/_zh_patch_backup/ (created by install_patch.py).

Usage:
    python restore_original.py            # restore everything
    python restore_original.py --story    # restore only data/story/text/jpn
"""
import os
import shutil
import sys

GAME = r"G:\SteamLibrary\steamapps\common\Getsuei Gakuen -kou-"
BACKUP = os.path.join(GAME, "_zh_patch_backup")


def restore(story_only=False):
    if not os.path.isdir(BACKUP):
        print("no backup directory:", BACKUP)
        return 1
    n = 0
    for root, _dirs, files in os.walk(BACKUP):
        for fn in files:
            src = os.path.join(root, fn)
            rel = os.path.relpath(src, BACKUP)
            if story_only and not rel.lower().startswith(os.path.join("data", "story", "text").lower()):
                continue
            dst = os.path.join(GAME, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            n += 1
    print("restored %d file(s) to original" % n)
    return 0


if __name__ == "__main__":
    sys.exit(restore("--story" in sys.argv))
