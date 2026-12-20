import os
import shutil
import time

import keys


def lowercase_dir(path):
    """Recursively rename files and directories to lowercase for Linux compatibility."""
    for root, dirs, files in os.walk(path, topdown=False):
        for name in files:
            src = os.path.join(root, name)
            dst = os.path.join(root, name.lower())
            if src != dst and not os.path.exists(dst):
                os.rename(src, dst)
        for name in dirs:
            src = os.path.join(root, name)
            dst = os.path.join(root, name.lower())
            if src != dst and not os.path.exists(dst):
                os.rename(src, dst)


def mods(d):
    mods = []
    if not os.path.exists(d):
        return mods

    # Find mod folders
    for m in os.listdir(d):
        moddir = os.path.join(d, m)
        if os.path.isdir(moddir):
            lowercase_dir(moddir)
            mods.append(moddir)
            keys.copy(moddir)

    return mods



def archive(path, folder, keep):
    """Copy path into folder, named after its last change, and keep the newest `keep` copies of it."""
    if not os.path.isfile(path) or os.path.getsize(path) == 0:
        return
    os.makedirs(folder, exist_ok=True)
    base = os.path.basename(path)
    stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime(os.path.getmtime(path)))
    dst = os.path.join(folder, f"{stamp}-{base}")
    if not os.path.exists(dst):
        shutil.copy2(path, dst + ".tmp")
        os.replace(dst + ".tmp", dst)
    for old in sorted(f for f in os.listdir(folder) if f.endswith("-" + base))[:-keep]:
        os.remove(os.path.join(folder, old))


def archive_safely(path, folder, keep):
    """A full disk or a wrong owner must not keep the server from starting."""
    try:
        archive(path, folder, keep)
    except OSError as e:
        print(f"[!] WARNING: could not keep a copy of {path}: {e}", flush=True)
