"""Logique de generation et mise a jour du sommaire Markdown."""
from __future__ import annotations

import re
import unicodedata

START = "<!-- mdtoc:start -->"
END = "<!-- mdtoc:end -->"
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")


def slugify(title: str, seen: dict[str, int]) -> str:
    """Ancre style GitHub : minuscules, accents retires, espaces -> tirets."""
    text = unicodedata.normalize("NFKD", title.strip().lower())
    text = "".join(c for c in text if not unicodedata.combining(c))
    text = re.sub(r"`", "", text)
    text = re.sub(r"[^\w\s\-]", "", text, flags=re.UNICODE)
    text = re.sub(r"\s+", "-", text.strip())
    text = re.sub(r"-+", "-", text).strip("-") or "section"
    count = seen.get(text, 0)
    seen[text] = count + 1
    if count:
        text = f"{text}-{count}"
    return text


def clean_title(raw: str) -> str:
    """Retire le formatage inline (liens, code, emphase) du titre."""
    title = re.sub(r"!\[([^\]]*)\]\([^\)]*\)", r"\1", raw)
    title = re.sub(r"\[([^\]]*)\]\([^\)]*\)", r"\1", title)
    title = title.replace("`", "").replace("**", "").replace("__", "")
    title = re.sub(r"(?<!\w)\*(?!\s)", "", title)
    title = re.sub(r"\*(?=\W|$)", "", title)
    return title.strip()


def extract_headings(lines: list[str]) -> list[tuple[int, str]]:
    """Extrait (niveau, titre) en ignorant les blocs de code clotures."""
    headings: list[tuple[int, str]] = []
    in_fence = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = HEADING_RE.match(stripped)
        if match:
            level = len(match.group(1))
            title = clean_title(match.group(2))
            if title:
                headings.append((level, title))
    return headings


def build_toc(headings: list[tuple[int, str]]) -> str:
    """Construit les lignes du sommaire avec indentation de 2 espaces/niveau."""
    seen: dict[str, int] = {}
    lines: list[str] = []
    for level, title in headings:
        anchor = slugify(title, seen)
        indent = "  " * (level - 1)
        lines.append(f"{indent}- [{title}](#{anchor})")
    return "\n".join(lines)


def update_content(text: str) -> tuple[str, bool]:
    """Insere ou met a jour le sommaire. Retourne (nouveau_texte, modifie)."""
    lines = text.splitlines()
    headings = extract_headings(lines)
    toc = build_toc(headings)
    block = f"{START}\n{toc}\n{END}" if toc else f"{START}\n{END}"

    if START in text and END in text:
        pattern = re.compile(
            re.escape(START) + r".*?" + re.escape(END), re.DOTALL
        )
        new_text = pattern.sub(block, text, count=1)
        return new_text, new_text != text

    # Pas de marqueurs : inserer avant le premier titre, sinon en tete de fichier.
    insert_at = 0
    for i, line in enumerate(lines):
        if HEADING_RE.match(line.strip()):
            insert_at = i
            break
    else:
        insert_at = 0
    new_lines = lines[:insert_at] + block.splitlines() + [""] + lines[insert_at:]
    new_text = "\n".join(new_lines)
    if text.endswith("\n"):
        new_text += "\n"
    return new_text, True


def is_up_to_date(text: str) -> bool:
    """Vrai si le sommaire est present et a jour."""
    if START not in text or END not in text:
        return False
    updated, changed = update_content(text)
    _ = updated
    return not changed
