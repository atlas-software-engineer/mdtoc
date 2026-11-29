"""Point d'entree CLI : mdtoc [options] FICHIER..."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import is_up_to_date, update_content


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="mdtoc",
        description="Insere ou met a jour le sommaire d'un fichier Markdown.",
    )
    parser.add_argument("files", nargs="+", help="Fichiers Markdown a traiter")
    parser.add_argument(
        "--check",
        action="store_true",
        help="Echoue (code 1) si le sommaire est absent ou perime, sans modifier.",
    )
    return parser.parse_args(argv)


def process(path: Path, check: bool) -> int:
    if not path.is_file():
        print(f"mdtoc: {path}: fichier introuvable", file=sys.stderr)
        return 2
    text = path.read_text(encoding="utf-8")
    if check:
        if is_up_to_date(text):
            print(f"OK {path}")
            return 0
        print(f"PERIME {path}", file=sys.stderr)
        return 1
    new_text, changed = update_content(text)
    if changed:
        path.write_text(new_text, encoding="utf-8")
        print(f"MAJ {path}")
    else:
        print(f"OK {path}")
    return 0


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    code = 0
    for name in args.files:
        result = process(Path(name), args.check)
        if result != 0:
            code = result
    return code


if __name__ == "__main__":
    raise SystemExit(main())
