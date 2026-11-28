from __future__ import annotations

import argparse
import html
import re
import sys
import unicodedata
from pathlib import Path
from urllib.parse import unquote


MARKDOWN_LINK = re.compile(r"!?\[(?:\\.|[^\\\]])*\]\(([^)]+)\)")
HTML_LINK = re.compile(r"""(?:href|src)\s*=\s*["']([^"']+)["']""", re.IGNORECASE)


def heading_slug(value: str) -> str:
    value = re.sub(r"<[^>]+>", "", value)
    value = re.sub(r"`([^`]*)`", r"\1", value)
    value = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", value)
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii").lower()
    value = re.sub(r"[^\w\s-]", "", value)
    return re.sub(r"[\s_-]+", "-", value).strip("-")


def markdown_anchors(path: Path) -> set[str]:
    text = path.read_text(encoding="utf-8")
    anchors = set(re.findall(r"""\bid=["']([^"']+)["']""", text, re.IGNORECASE))
    counts: dict[str, int] = {}
    for heading in re.findall(r"(?m)^\s{0,3}#{1,6}\s+(.+?)\s*#*\s*$", text):
        slug = heading_slug(heading)
        occurrence = counts.get(slug, 0)
        anchors.add(slug if occurrence == 0 else f"{slug}-{occurrence}")
        counts[slug] = occurrence + 1
    return anchors


def links_in(path: Path) -> list[tuple[int, str]]:
    text = path.read_text(encoding="utf-8")
    text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    found: list[tuple[int, str]] = []
    for pattern in (MARKDOWN_LINK, HTML_LINK):
        for match in pattern.finditer(text):
            target = html.unescape(match.group(1).strip().strip("<>"))
            line = text.count("\n", 0, match.start()) + 1
            found.append((line, target))
    return found


def check_roots(roots: list[Path]) -> list[str]:
    errors: list[str] = []
    for root in roots:
        root = root.resolve()
        if not root.is_dir():
            errors.append(f"Missing repository directory: {root}")
            continue
        markdown = sorted(root.rglob("*.md"))
        anchor_cache: dict[Path, set[str]] = {}
        for source in markdown:
            for line, target in links_in(source):
                if not target or re.match(r"^[a-z][a-z0-9+.-]*:", target, re.IGNORECASE):
                    continue
                destination, separator, fragment = target.partition("#")
                destination_path = (source.parent / unquote(destination)).resolve() if destination else source
                try:
                    destination_path.relative_to(root)
                except ValueError:
                    errors.append(f"{source}:{line}: link escapes repository: {target}")
                    continue
                if not destination_path.is_file():
                    errors.append(f"{source}:{line}: missing target: {target}")
                    continue
                if separator and fragment and destination_path.suffix.lower() == ".md":
                    anchors = anchor_cache.setdefault(destination_path, markdown_anchors(destination_path))
                    if unquote(fragment) not in anchors:
                        errors.append(f"{source}:{line}: missing anchor: {target}")
    return errors


def main() -> int:
    default_public = Path(__file__).resolve().parents[1]
    defaults = [default_public, default_public.parent / "interview-prep-private"]
    parser = argparse.ArgumentParser(description="Check local links and anchors in the handbook repositories.")
    parser.add_argument("roots", nargs="*", type=Path, default=defaults)
    args = parser.parse_args()
    errors = check_roots(args.roots)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        print(f"Found {len(errors)} broken local link(s).", file=sys.stderr)
        return 1
    print(f"✅ Checked local Markdown links and anchors in {len(args.roots)} repositories.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
