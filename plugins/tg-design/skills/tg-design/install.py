"""Installs the tgui kit (kit/tgui) into a project.

    python <SKILL>/install.py <project> [--into tgui] [--check] [--force]

--into    where the package goes inside the project (default: tgui; e.g. bot/app/tgui)
--check   only report: missing, different (CONFLICTS) or up to date; exit 1 if not up to date
--force   overwrite files that differ (only after the person agreed: their version is lost)

Files of the project are never overwritten silently: a different file is listed as a CONFLICT.
icons.json is the project's own once installed (its custom emoji pack): it is never overwritten.
"""

import argparse
import shutil
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parent / "kit" / "tgui"
OWN = {"icons.json"}  # belongs to the project after the first install


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("project")
    p.add_argument("--into", default="tgui")
    p.add_argument("--check", action="store_true")
    p.add_argument("--force", action="store_true")
    a = p.parse_args()
    dst = Path(a.project).resolve() / a.into
    missing, conflicts, same = [], [], []
    for src in sorted(KIT.glob("*")):
        if src.is_dir():
            continue
        target = dst / src.name
        if not target.exists():
            missing.append(src.name)
        elif target.read_bytes().replace(b"\r\n", b"\n") == src.read_bytes().replace(b"\r\n", b"\n"):
            same.append(src.name)
        elif src.name not in OWN:
            conflicts.append(src.name)
    if a.check:
        print(f"tgui in {dst}: {len(same)} up to date, missing: {missing or '-'}, CONFLICTS: {conflicts or '-'}")
        return 1 if missing or conflicts else 0
    dst.mkdir(parents=True, exist_ok=True)
    for name in missing + (conflicts if a.force else []):
        shutil.copyfile(KIT / name, dst / name)
        print(f"  + {a.into}/{name}")
    if conflicts and not a.force:
        print("CONFLICTS (the project's version differs; ask the person which is right, then --force):")
        for name in conflicts:
            print(f"  ! {a.into}/{name}")
        return 1
    print(f"tgui installed in {dst}. Needs aiogram >= 3.34. Import: from {a.into.replace('/', '.')} import Screen, Renderer")
    return 0


if __name__ == "__main__":
    sys.exit(main())
