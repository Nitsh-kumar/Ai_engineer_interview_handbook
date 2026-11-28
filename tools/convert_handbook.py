from __future__ import annotations

import argparse
import html
import json
import re
import sys
import unicodedata
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from typing import Iterable
from urllib.parse import unquote


WORKSPACE = Path(__file__).resolve().parents[2]
PUBLIC_NAME = "ai-engineer-interview-handbook"
PRIVATE_NAME = "interview-prep-private"
VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input",
    "link", "meta", "param", "source", "track", "wbr",
}
SKIP_TAGS = {
    "script", "style", "nav", "header", "button", "input", "select",
    "option", "label", "canvas", "noscript",
}
BLOCK_TAGS = {
    "blockquote", "details", "dl", "figure", "h3", "h4", "h5", "hr",
    "ol", "p", "pre", "table", "ul", "svg", "img",
}
SVG_WHITE_THEME = (
    ":root{--paper:#fff;--ink:#000;--muted:#333;"
    "--line:#b8b8b8;--accent:#000;--code:#f2f2f2}"
)
EXPECTED_TOPIC_HEADINGS = (
    "interview question",
    "key takeaway",
    "concept",
    "how it works",
    "example",
    "strong answer",
    "failure modes",
    "trade-offs",
    "follow-up questions",
)


@dataclass(frozen=True)
class PrivacyConfig:
    private_markers: tuple[str, ...]
    context_markers: tuple[str, ...]
    revision_prefix: str
    revision_filename: str
    svg_label: str


def load_privacy_config(path: Path) -> PrivacyConfig:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Privacy configuration must be a JSON object: {path}")

    def strings(name: str) -> tuple[str, ...]:
        value = data.get(name)
        if not isinstance(value, list) or not value:
            raise ValueError(f"Privacy configuration requires a nonempty {name} list.")
        result = []
        for item in value:
            if not isinstance(item, str) or not item.strip():
                raise ValueError(f"Privacy configuration {name} entries must be nonempty strings.")
            result.append(item)
        return tuple(result)

    def string(name: str) -> str:
        value = data.get(name)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Privacy configuration requires a nonempty {name} string.")
        return value

    private_markers = strings("private_markers")
    context_markers = strings("context_markers")
    revision_filename = string("revision_filename")
    if "/" in revision_filename or "\\" in revision_filename or revision_filename in {".", ".."}:
        raise ValueError("Privacy configuration revision_filename must be a filename.")
    return PrivacyConfig(
        private_markers=private_markers,
        context_markers=context_markers,
        revision_prefix=string("revision_prefix"),
        revision_filename=revision_filename,
        svg_label=string("svg_label"),
    )


@dataclass
class Node:
    tag: str
    attrs: dict[str, str | None] = field(default_factory=dict)
    parent: Node | None = None
    start: int = -1
    end: int = -1
    data: str = ""
    children: list[Node] = field(default_factory=list)


class DocumentParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("root")
        self.stack = [self.root]
        self.position = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        node = Node(tag, dict(attrs), self.stack[-1], self.position)
        self.position += 1
        self.stack[-1].children.append(node)
        if tag not in VOID_TAGS:
            self.stack.append(node)
        else:
            node.end = self.position

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        node = Node(tag, dict(attrs), self.stack[-1], self.position)
        self.position += 1
        node.end = self.position
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag: str) -> None:
        self.position += 1
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                for closed in self.stack[index:]:
                    closed.end = self.position
                del self.stack[index:]
                return

    def handle_data(self, data: str) -> None:
        node = Node("#text", parent=self.stack[-1], start=self.position, end=self.position + 1, data=data)
        self.position += 1
        self.stack[-1].children.append(node)

    def close(self) -> None:
        super().close()
        for node in self.stack[1:]:
            node.end = self.position
        self.root.end = self.position


@dataclass
class Section:
    heading: Node
    title: str
    part_number: int | None
    part_title: str
    nodes: list[Node]
    content_end: int
    original_id: str | None = None
    topic_title: str = ""
    destinations: list[str] = field(default_factory=list)
    topic: bool = False


def walk(node: Node) -> Iterable[Node]:
    yield node
    for child in node.children:
        yield from walk(child)


def text_content(node: Node) -> str:
    if node.tag == "#text":
        return node.data
    return "".join(text_content(child) for child in node.children)


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", value.replace("\xa0", " ")).strip()


def heading_slug(value: str) -> str:
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii").lower()
    value = re.sub(r"[^\w\s-]", "", value)
    return re.sub(r"[\s_-]+", "-", value).strip("-")


def file_slug(value: str) -> str:
    value = value.replace("&", " and ").replace("+", " plus ")
    value = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii").lower()
    return re.sub(r"-+", "-", re.sub(r"[^a-z0-9]+", "-", value)).strip("-")


def marker_match(value: str, privacy: PrivacyConfig) -> str | None:
    for marker in (*privacy.private_markers, *privacy.context_markers):
        if re.search(re.escape(marker), value, re.IGNORECASE):
            return marker
    if re.search(r"§\s*12\.[1-5](?:\b|\.)", value):
        return "private section reference"
    return None


def first_h2_end(node: Node) -> int:
    for item in walk(node):
        if item is not node and item.tag == "h2":
            return item.start
    return 10**18


def nodes_between(root: Node, start: int, end: int) -> list[Node]:
    selected: list[Node] = []

    def visit(parent: Node) -> None:
        for child in parent.children:
            if child.end <= start or child.start >= end:
                continue
            if child.start >= start and child.end <= end:
                selected.append(child)
            else:
                visit(child)

    visit(root)
    return selected


def build_sections(root: Node) -> tuple[list[Section], list[Node]]:
    all_nodes = list(walk(root))
    headings = [node for node in all_nodes if node.tag in {"h1", "h2"}]
    h1s = [node for node in headings if node.tag == "h1"]
    h2s = [node for node in headings if node.tag == "h2"]
    part_for_heading: dict[int, tuple[int | None, str]] = {}
    current: tuple[int | None, str] = (None, "AI / GenAI Engineer Interview Handbook")
    for heading in h1s:
        title = clean_text(text_content(heading))
        match = re.match(r"Part\s+(\d+)\s*[—-]\s*(.+)", title)
        current = (int(match.group(1)), title) if match else (None, title)
        part_for_heading[heading.start] = current

    sections: list[Section] = []
    for index, heading in enumerate(h2s):
        previous_h1 = next((h for h in reversed(h1s) if h.start < heading.start), None)
        part_number, part_title = part_for_heading.get(
            previous_h1.start if previous_h1 else -1, (None, "Intro")
        )
        end = next(
            (candidate.start for candidate in headings[index + 1:] if candidate.start > heading.start),
            10**18,
        )
        content_start = heading.end
        section_nodes = nodes_between(root, content_start, end)
        title = clean_text(text_content(heading))
        id_match = re.match(r"(\d+\.\d+(?:\.\d+)?)\s+(.+)", title)
        sections.append(Section(
            heading=heading,
            title=title,
            part_number=part_number,
            part_title=part_title,
            nodes=section_nodes,
            content_end=end,
            original_id=id_match.group(1) if id_match else None,
            topic_title=id_match.group(2).strip() if id_match else title,
        ))
    return sections, h1s


def topic_location(part: int, original_id: str, title: str) -> tuple[str, int]:
    if part in {1, 2, 3, 4, 5}:
        folders = {
            1: "01-python",
            2: "02-backend-fastapi",
            3: "03-sql-databases",
            4: "04-redis-caching",
            5: "05-queues-celery",
        }
        return f"docs/{folders[part]}", int(original_id.split(".")[1])
    if part == 6:
        if original_id in {f"6.{number}" for number in range(1, 9)} | {"6.21", "6.22", "6.23"}:
            order = [f"6.{number}" for number in range(1, 9)] + ["6.21", "6.22", "6.23"]
            return "docs/06-llm-internals-inference", order.index(original_id) + 1
        if original_id in {f"6.{number}" for number in range(9, 14)} | {"6.12.1", "6.24", "6.25"}:
            order = ["6.9", "6.10", "6.11", "6.12", "6.12.1", "6.13", "6.24", "6.25"]
            return "docs/07-prompting-and-model-selection", order.index(original_id) + 1
        order = [f"6.{number}" for number in range(14, 21)] + ["6.26"]
        return "docs/08-llmops-and-safety", order.index(original_id) + 1
    folders = {
        7: "09-rag",
        8: "10-agents",
        9: "11-mcp",
        10: "12-ai-system-design",
        11: "13-deployment-azure",
    }
    return f"docs/{folders[part]}", int(original_id.split(".")[1])


def assign_destinations(sections: list[Section], privacy: PrivacyConfig) -> None:
    intro_names = {
        "master index": ["README.md"],
        "interview priority map": ["README.md"],
        "fast preparation tracks": ["ROADMAP.md"],
        "hands-on practice checklist": ["labs/README.md"],
    }
    private_topics = {
        "12.1": "pitch/tell-me-about-yourself.md",
        "12.1.1": "project-evidence/compact-project-evidence-checklist.md",
        "12.2": "pitch/tell-me-about-recent-project.md",
        "12.3": "project-evidence/architecture-flow-and-ai-pipeline.md",
        "12.4": "project-evidence/queues-database-and-safety.md",
        "12.5": "behavioral-stories/behavioral-and-situational-questions.md",
        "12.8": "mock-interviews/three-round-mock-practice.md",
        "12.9": "project-evidence/sources.md",
    }
    for section in sections:
        title_lower = section.title.lower()
        if section.part_number is None:
            if title_lower.startswith("🧭 start here"):
                section.destinations = ["README.md"]
            elif title_lower in intro_names:
                section.destinations = intro_names[title_lower]
            else:
                section.destinations = [f"docs/00-start-here/{file_slug(section.title)}.md"]
            if title_lower == "master index":
                section.destinations = []
            continue

        part = section.part_number
        if section.original_id and part in range(1, 12):
            folder, number = topic_location(part, section.original_id, section.topic_title)
            section.destinations = [f"{folder}/{number:02d}-{file_slug(section.topic_title)}.md"]
            section.topic = True
        elif part in range(1, 12) and "sources" in title_lower:
            if part == 6:
                section.destinations = [
                    "docs/06-llm-internals-inference/sources.md",
                    "docs/07-prompting-and-model-selection/sources.md",
                    "docs/08-llmops-and-safety/sources.md",
                ]
            else:
                folder = {
                    1: "01-python", 2: "02-backend-fastapi", 3: "03-sql-databases",
                    4: "04-redis-caching", 5: "05-queues-celery", 7: "09-rag",
                    8: "10-agents", 9: "11-mcp", 10: "12-ai-system-design",
                    11: "13-deployment-azure",
                }[part]
                section.destinations = [f"docs/{folder}/sources.md"]
        elif part == 5 and title_lower == "operational rehearsal":
            section.destinations = ["docs/05-queues-celery/README.md"]
        elif part == 12 and section.original_id in private_topics:
            section.destinations = [f"../{PRIVATE_NAME}/{private_topics[section.original_id]}"]
        elif part == 12 and section.original_id in {"12.6", "12.7"}:
            section.destinations = ["labs/python-backend/" if section.original_id == "12.6" else "labs/applied-ai/"]
        elif part == 13:
            lower = section.title.lower()
            if "python and backend rapid revision" in lower:
                section.destinations = ["docs/99-final-revision/60-minute-revision-route.md"]
            elif lower.startswith("python —"):
                section.destinations = ["docs/01-python/revision.md"]
            elif lower.startswith("backend / fastapi"):
                section.destinations = ["docs/02-backend-fastapi/revision.md"]
            elif lower.startswith("sql / databases"):
                section.destinations = ["docs/03-sql-databases/revision.md"]
            elif lower.startswith("redis / celery"):
                section.destinations = [
                    "docs/04-redis-caching/revision.md",
                    "docs/05-queues-celery/revision.md",
                ]
            elif lower.startswith("llm architecture"):
                section.destinations = [
                    "docs/06-llm-internals-inference/revision.md",
                    "docs/07-prompting-and-model-selection/revision.md",
                    "docs/08-llmops-and-safety/revision.md",
                ]
            elif lower.startswith("rag —"):
                section.destinations = ["docs/09-rag/revision.md"]
            elif lower.startswith("agents and mcp"):
                section.destinations = ["docs/10-agents/revision.md", "docs/11-mcp/revision.md"]
            elif lower.startswith("system design and deployment"):
                section.destinations = [
                    "docs/12-ai-system-design/revision.md",
                    "docs/13-deployment-azure/revision.md",
                ]
            elif lower.startswith(privacy.revision_prefix.lower()):
                section.destinations = [
                    f"../{PRIVATE_NAME}/revision/{privacy.revision_filename}"
                ]
            elif lower.startswith("🎯 hello interview"):
                section.destinations = ["docs/99-final-revision/external-resources.md"]


def marker_text(node: Node, svg_raw: dict[int, str]) -> str:
    if node.tag == "#text":
        return node.data
    if node.tag == "svg":
        return svg_raw.get(node.start, "") + " " + text_content(node)
    values = [str(value or "") for key, value in node.attrs.items() if key in {"href", "src", "alt", "title"}]
    return " ".join(values) + " " + "".join(marker_text(child, svg_raw) for child in node.children)


def semantic_blocks(nodes: list[Node]) -> list[Node]:
    blocks: list[Node] = []

    def visit(node: Node) -> None:
        if node.tag == "#text":
            parent = node.parent
            if parent and str(parent.attrs.get("class") or "").lower() == "eyebrow":
                return
            if re.match(r"\s*PAGE\s+\d+\s*[·|]", node.data, re.IGNORECASE):
                return
            if node.data.strip():
                blocks.append(node)
            return
        if node.tag in SKIP_TAGS:
            return
        class_names = str(node.attrs.get("class") or "").lower()
        if any(name in class_names for name in (
            "progress", "review-control", "due-review", "toolbar",
            "sidebar", "page-number", "page-footer", "storage-warning", "localtoc",
        )):
            return
        if node.tag in {"p", "div"} and re.match(
            r"PAGE\s+\d+\s*[·|]", clean_text(text_content(node)), re.IGNORECASE
        ):
            return
        if node.tag in BLOCK_TAGS or any(
            name in class_names for name in ("rev60-weak-box", "interview-tip", "callout")
        ):
            blocks.append(node)
            return
        if node.tag in {"div", "section", "main", "article", "summary"}:
            for child in node.children:
                visit(child)
            return
        blocks.append(node)

    for node in nodes:
        visit(node)
    return blocks


def all_descendants(node: Node, tag: str) -> list[Node]:
    return [child for child in walk(node) if child is not node and child.tag == tag]


def direct_list_items(node: Node) -> list[Node]:
    return [child for child in node.children if child.tag == "li"]


def raw_html(node: Node, anchor_resolver=None) -> str:
    if node.tag == "#text":
        return html.escape(node.data, quote=False)
    if node.tag in SKIP_TAGS:
        return ""
    if node.tag == "svg":
        return ""
    attrs = []
    for name, value in node.attrs.items():
        if name.lower().startswith("on") or name.lower() in {"class"}:
            continue
        if value is None:
            attrs.append(name)
            continue
        if name == "href" and value.startswith("#") and anchor_resolver:
            value = anchor_resolver(value[1:])
        attrs.append(f'{name}="{html.escape(value, quote=True)}"')
    start = f"<{node.tag}{(' ' + ' '.join(attrs)) if attrs else ''}>"
    if node.tag in VOID_TAGS:
        return start
    body = "".join(raw_html(child, anchor_resolver) for child in node.children)
    return f"{start}{body}</{node.tag}>"


class MarkdownRenderer:
    def __init__(
        self,
        public_root: Path,
        source_text: str,
        raw_svg_by_position: dict[int, str],
        sections: list[Section],
        private_excerpts: list[tuple[str, str]],
        source_root: Node,
        privacy: PrivacyConfig,
    ) -> None:
        self.public_root = public_root
        self.source_text = source_text
        self.raw_svg_by_position = raw_svg_by_position
        self.sections = sections
        self.private_excerpts = private_excerpts
        self.source_root = source_root
        self.privacy = privacy
        self.anchor_map: dict[str, tuple[str, str]] = {}
        self.svg_counts: dict[str, int] = {}
        self.raw_html_tables = 0
        self.code_blocks = 0
        self.link_references: list[tuple[str, str]] = []
        self.prepare_anchors()

    def prepare_anchors(self) -> None:
        part_overviews = {
            1: "docs/01-python/README.md",
            2: "docs/02-backend-fastapi/README.md",
            3: "docs/03-sql-databases/README.md",
            4: "docs/04-redis-caching/README.md",
            5: "docs/05-queues-celery/README.md",
            6: "docs/06-llm-internals-inference/README.md",
            7: "docs/09-rag/README.md",
            8: "docs/10-agents/README.md",
            9: "docs/11-mcp/README.md",
            10: "docs/12-ai-system-design/README.md",
            11: "docs/13-deployment-azure/README.md",
        }
        if self.source_root:
            for heading in (node for node in walk(self.source_root) if node.tag == "h1"):
                match = re.match(r"Part\s+(\d+)\s*[—-]", clean_text(text_content(heading)))
                if not match:
                    continue
                part = int(match.group(1))
                destination = part_overviews.get(part)
                if part == 12:
                    destination = f"../{PRIVATE_NAME}/pitch/speaking-and-evidence-rules.md"
                elif part == 13:
                    destination = "docs/99-final-revision/60-minute-revision-route.md"
                if not destination:
                    continue
                source_id = str(heading.attrs.get("id") or "")
                if source_id:
                    self.anchor_map[source_id] = (destination, "")
                    alias = source_id.split("--", 1)[0]
                    self.anchor_map[alias] = (destination, "")
                next_heading = min(
                    (section.heading.start for section in self.sections if section.heading.start > heading.start),
                    default=heading.end,
                )
                for node in walk(self.source_root):
                    ident = node.attrs.get("id")
                    if ident and heading.start <= node.start < next_heading:
                        self.anchor_map.setdefault(str(ident), (destination, str(ident)))
        for section in self.sections:
            if not section.destinations:
                continue
            destination = section.destinations[0]
            is_lab_section = section.part_number == 12 and section.original_id in {"12.6", "12.7"}
            if is_lab_section:
                destination = "labs/README.md"
            heading_id = section.heading.attrs.get("id")
            if heading_id:
                fragment = "" if is_lab_section else heading_slug(section.topic_title)
                self.anchor_map[str(heading_id)] = (destination, fragment)
            for node in walk(section.heading.parent or section.heading):
                if node.tag not in {"h3", "h4", "h5"}:
                    continue
                if not any(start <= node.start < end for start, end in [self.section_bounds(section)]):
                    continue
                ident = node.attrs.get("id")
                if ident:
                    fragment = "" if is_lab_section else heading_slug(clean_text(text_content(node)))
                    self.anchor_map[str(ident)] = (destination, fragment)
            for node in walk(section.heading.parent or section.heading):
                if not any(start <= node.start < end for start, end in [self.section_bounds(section)]):
                    continue
                ident = node.attrs.get("id")
                if ident and node.tag not in {"h2", "h3", "h4", "h5"}:
                    fragment = "" if is_lab_section else str(ident)
                    self.anchor_map.setdefault(str(ident), (destination, fragment))
        for section in self.sections:
            if section.part_number != 13 or "questions" not in section.title.lower():
                    continue
            entries = [
                    node for node in walk(section.heading.parent or section.heading)
                    if node.tag == "li" and section.heading.end <= node.start < section.content_end
            ]
            for destination, numbers in self.revision_question_groups(section, entries).items():
                    for index, entry in enumerate(entries, 1):
                        if index not in numbers:
                            continue
                        for node in walk(entry):
                            ident = node.attrs.get("id")
                            if ident:
                                self.anchor_map[str(ident)] = (destination, str(ident))
        self.anchor_map["master-index"] = ("README.md", "parts")
        self.anchor_map["revision--60-min-route"] = (
            "docs/99-final-revision/60-minute-revision-route.md",
            "part-13-60-minute-revision-route-final-revision-sheet",
        )
        for section in self.sections:
            if section.part_number == 2 and section.original_id in {"2.11", "2.12"}:
                alias = "backend-orm" if section.original_id == "2.11" else "backend-testing"
                self.anchor_map[alias] = (
                    section.destinations[0],
                    heading_slug(section.topic_title),
                )
            if section.title.lower().startswith("🎯 hello interview preparation hub"):
                target = (section.destinations[0], heading_slug(section_file_title(section)))
                self.anchor_map["revision-hi-delivery-frameworks"] = target
                self.anchor_map["revision--hi-delivery-frameworks"] = target
        for section in self.sections:
            if section.title.lower() == "master index":
                ident = section.heading.attrs.get("id")
                if ident:
                    self.anchor_map[str(ident)] = ("README.md", "parts")

    @staticmethod
    def section_bounds(section: Section) -> tuple[int, int]:
        return section.heading.end, section.content_end

    def revision_question_groups(
        self,
        section: Section,
        entries: list[Node],
    ) -> dict[str, set[int]]:
        title = section.title
        if title.startswith("Redis / Celery"):
            return {
                "docs/04-redis-caching/revision.md": set(range(1, 6)) | {11},
                "docs/05-queues-celery/revision.md": set(range(6, 11)) | {12},
            }
        if title.startswith("LLM Architecture"):
            return {
                "docs/06-llm-internals-inference/revision.md": set(range(1, 16)) | set(range(31, 39)),
                "docs/07-prompting-and-model-selection/revision.md": set(range(16, 22)) | {50},
                "docs/08-llmops-and-safety/revision.md": set(range(22, 31)) | set(range(39, 50)),
            }
        if title.startswith("Agents and MCP"):
            return {
                "docs/10-agents/revision.md": set(range(1, 17)) | set(range(26, 33)) | set(range(38, 41)),
                "docs/11-mcp/revision.md": set(range(17, 26)) | set(range(33, 38)),
            }
        if title.startswith("System Design and Deployment"):
            return {
                "docs/12-ai-system-design/revision.md": set(range(1, 19)) | set(range(31, 39)),
                "docs/13-deployment-azure/revision.md": set(range(19, 31)) | set(range(39, 43)),
            }
        if title.lower().startswith(self.privacy.revision_prefix.lower()):
            return {f"../{PRIVATE_NAME}/revision/{self.privacy.revision_filename}": set(range(1, 36))}
        return {section.destinations[0]: set(range(1, len(entries) + 1))}

    def link_target(self, source_id: str, current_path: str) -> str:
        mapped = self.anchor_map.get(source_id)
        if not mapped:
            if current_path.startswith("private/"):
                return ""
            return "#" + heading_slug(source_id.replace("-", " "))
        destination, fragment = mapped
        if destination.startswith("../"):
            return ""
        if current_path.startswith("private/"):
            return ""
        if destination == current_path:
            return "#" + fragment if fragment else ""
        current_dir = PurePosixPath(current_path).parent
        target_path = PurePosixPath(destination)
        import posixpath
        relative = posixpath.relpath(str(target_path), str(current_dir))
        return f"{relative}#{fragment}" if fragment else relative

    @staticmethod
    def anchor_html(node: Node) -> str:
        ident = node.attrs.get("id")
        if not ident:
            return ""
        return f'<a id="{html.escape(str(ident), quote=True)}"></a>'

    def render_inline(self, node: Node, current_path: str, svg_context: tuple[str, str] | None = None) -> str:
        if node.tag == "#text":
            return re.sub(r"\s+", " ", node.data.replace("\xa0", " "))
        if node.tag in SKIP_TAGS or node.tag == "svg":
            return ""
        tag = node.tag
        anchor = self.anchor_html(node)
        content = "".join(self.render_inline(child, current_path, svg_context) for child in node.children)
        if tag in {"strong", "b"}:
            return anchor + (f"**{content}**" if content else "")
        if tag in {"em", "i"}:
            return anchor + (f"*{content}*" if content else "")
        if tag == "code":
            value = content.strip("`")
            fence = "`" * max(1, max((len(run) for run in re.findall(r"`+", value)), default=0) + 1)
            return anchor + f"{fence}{value}{fence}"
        if tag == "a":
            href = str(node.attrs.get("href") or "")
            if href.startswith("#"):
                target = self.link_target(href[1:], current_path)
                if not target:
                    return anchor + content
                self.link_references.append((current_path, target))
                return anchor + (f"[{content}]({target})" if content else "")
            if current_path.startswith("private/") and href and not href.lower().startswith(("https:", "http:", "mailto:")):
                return anchor + content
            if re.fullmatch(r"part-\d+", href):
                target = self.link_target(href, current_path)
                if target:
                    self.link_references.append((current_path, target))
                    return anchor + (f"[{content}]({target})" if content else "")
            if re.match(r"^(?:\.\./)+labs/", href, re.IGNORECASE):
                import posixpath
                target = posixpath.relpath("labs/README.md", str(PurePosixPath(current_path).parent))
                self.link_references.append((current_path, target))
                return anchor + (f"[{content}]({target})" if content else "")
            if href and not href.lower().startswith(("javascript:", "data:")):
                self.link_references.append((current_path, href))
                return anchor + (f"[{content}]({href})" if content else "")
            return anchor + content
        if tag == "br":
            return anchor + "  \n"
        if tag == "img":
            alt = str(node.attrs.get("alt") or "")
            src = str(node.attrs.get("src") or "")
            if src:
                self.link_references.append((current_path, src))
                return anchor + f"![{alt}]({src})"
            return anchor + alt
        if tag in {"sup", "sub"}:
            return anchor + f"<{tag}>{content}</{tag}>"
        return anchor + content

    def render_sequence(self, nodes: list[Node], current_path: str, section: Section) -> str:
        blocks: list[str] = []
        inline_run: list[Node] = []

        def flush_inline() -> None:
            if inline_run:
                value = "".join(self.render_inline(node, current_path) for node in inline_run).strip()
                if value:
                    if marker_match(value, self.privacy) and not current_path.startswith("private/"):
                        private_value = "".join(
                            self.render_inline(node, "private/" + current_path) for node in inline_run
                        ).strip()
                        self.private_excerpts.append((section.title, private_value))
                    else:
                        blocks.append(value)
                inline_run.clear()

        for node in nodes:
            class_names = str(node.attrs.get("class") or "").lower()
            if (
                node.tag == "article"
                and "rev60-card" in class_names
                and not current_path.startswith("private/")
                and (node.attrs.get("data-block") == "b1" or marker_match(text_content(node), self.privacy))
            ):
                private_content = self.render_sequence(
                    node.children, "private/" + current_path, section
                ).strip()
                if private_content:
                    self.private_excerpts.append((section.title, private_content))
                continue
            if node.tag == "#text" or node.tag not in BLOCK_TAGS | SKIP_TAGS:
                if node.tag == "#text" or node.tag not in {"div", "section", "main", "article", "summary"}:
                    inline_run.append(node)
                else:
                    flush_inline()
                    blocks.extend(self.render_sequence(node.children, current_path, section).split("\n\n"))
                continue
            flush_inline()
            if node.tag in SKIP_TAGS:
                continue
            rendered = self.render_block(node, current_path, section)
            if rendered.strip():
                if rendered.startswith("__PRIVATE__"):
                    self.private_excerpts.append((section.title, rendered.removeprefix("__PRIVATE__")))
                elif marker_match(rendered, self.privacy) and not current_path.startswith("private/") and node.tag not in {"svg", "table", "ul", "ol"}:
                    private_rendered = self.render_block(node, "private/" + current_path, section)
                    self.private_excerpts.append((section.title, private_rendered))
                else:
                    blocks.append(rendered)
        flush_inline()
        return "\n\n".join(block.strip() for block in blocks if block.strip())

    def render_block(self, node: Node, current_path: str, section: Section) -> str:
        if node.tag == "#text":
            value = clean_text(node.data)
            return value
        if node.tag in {"h3", "h4", "h5"}:
            level = {"h3": 2, "h4": 3, "h5": 4}[node.tag]
            return f"{'#' * level} {clean_text(text_content(node))}"
        if node.tag == "pre":
            code = text_content(node)
            lang = infer_language(node, code)
            longest = max((len(run) for run in re.findall(r"`+", code)), default=2)
            fence = "`" * max(3, longest + 1)
            self.code_blocks += 1
            body = code if code.endswith("\n") else code + "\n"
            return f"{fence}{lang}\n{body}{fence}"
        if node.tag == "svg":
            raw = self.raw_svg_by_position.get(node.start, "")
            label = str(node.attrs.get("aria-label") or clean_text(text_content(node)) or section.topic_title)
            if not current_path.startswith("private/"):
                private_label, raw = split_private_svg(raw, self.privacy)
                if private_label:
                    self.private_excerpts.append((section.title, private_label))
            folder = PurePosixPath(current_path).parent.name
            if folder == ".":
                folder = "root"
            topic_slug = file_slug(section.topic_title or section.title)
            key = f"{folder}-{topic_slug}"
            self.svg_counts[key] = self.svg_counts.get(key, 0) + 1
            asset = f"assets/diagrams/{key}-{self.svg_counts[key]}.svg"
            raw = make_svg_standalone(raw)
            self.write_output(asset, raw)
            import posixpath
            relative = posixpath.relpath(asset, str(PurePosixPath(current_path).parent))
            self.link_references.append((current_path, relative))
            alt_text = label.replace("\\", "\\\\").replace("[", r"\[").replace("]", r"\]")
            return f"![{alt_text}]({relative})"
        if node.tag == "table":
            return self.render_table(node, current_path, section)
        if node.tag in {"ul", "ol"}:
            return self.render_list(node, current_path, section)
        if node.tag == "blockquote":
            content = self.render_sequence(node.children, current_path, section)
            return "\n".join("> " + line if line else ">" for line in content.splitlines())
        if node.tag == "figure":
            return self.render_sequence(node.children, current_path, section)
        if node.tag == "details":
            summary = next((child for child in node.children if child.tag == "summary"), None)
            body = [child for child in node.children if child is not summary]
            parts = []
            if summary:
                parts.append(f"**{clean_text(text_content(summary))}**")
            parts.append(self.render_sequence(body, current_path, section))
            return "\n\n".join(part for part in parts if part)
        if node.tag == "hr":
            return "---"
        if node.tag == "img":
            return self.render_inline(node, current_path)

        content = self.render_sequence(node.children, current_path, section)
        if marker_match(content, self.privacy) and not current_path.startswith("private/"):
            return "__PRIVATE__" + content
        class_names = str(node.attrs.get("class") or "").lower()
        if any(name in class_names for name in ("rev60-weak-box", "interview-tip", "callout")):
            return "\n".join("> " + line if line else ">" for line in content.splitlines())
        return content

    def render_list(self, node: Node, current_path: str, section: Section) -> str:
        items = direct_list_items(node)
        rendered_items: list[str] = []
        ordered = node.tag == "ol"
        start_value = int(node.attrs.get("start") or 1)
        for index, item in enumerate(items):
            if marker_match(text_content(item), self.privacy) and not current_path.startswith("private/"):
                private_content = self.render_sequence(
                    item.children, "private/" + current_path, section
                ).strip()
                self.private_excerpts.append((section.title, private_content))
                continue
            content = self.render_sequence(item.children, current_path, section).strip()
            marker = f"{start_value + index}. " if ordered else "- "
            lines = content.splitlines() or [""]
            anchor = self.anchor_html(item)
            rendered_items.append(marker + anchor + lines[0] + "".join("\n  " + line for line in lines[1:]))
        return "\n".join(rendered_items)

    def render_table(self, table: Node, current_path: str, section: Section) -> str:
        rows = [node for node in walk(table) if node.tag == "tr"]
        if any(
            (node.attrs.get("rowspan") not in (None, "1"))
            or (node.attrs.get("colspan") not in (None, "1"))
            for row in rows for node in walk(row) if node.tag in {"td", "th"}
        ) or any(
            node.tag in {"p", "ul", "ol", "div", "section", "details", "pre", "blockquote", "table"}
            for row in rows for cell in walk(row) if cell.tag in {"td", "th"}
            for node in walk(cell) if node is not cell
        ):
            self.raw_html_tables += 1
            private_rows = [row for row in rows if marker_match(text_content(row), self.privacy)]
            if not current_path.startswith("private/"):
                for row in private_rows:
                    self.private_excerpts.append((section.title, raw_html(row, lambda x: self.link_target(x, current_path))))
            raw = raw_html(table, lambda x: self.link_target(x, current_path))
            if not current_path.startswith("private/"):
                for row in private_rows:
                    raw = raw.replace(raw_html(row, lambda x: self.link_target(x, current_path)), "")
            return raw

        public_rows = []
        for row in rows:
            cells = [cell for cell in row.children if cell.tag in {"td", "th"}]
            values = [self.render_inline_sequence(cell.children, current_path) for cell in cells]
            if marker_match(" ".join(values), self.privacy) and not current_path.startswith("private/"):
                private_values = [
                    self.render_inline_sequence(cell.children, "private/" + current_path)
                    for cell in cells
                ]
                self.private_excerpts.append((section.title, " | ".join(private_values)))
            else:
                public_rows.append((row, values))
        if not public_rows:
            return ""
        header_index = next((i for i, (row, _) in enumerate(public_rows)
                             if any(cell.tag == "th" for cell in row.children)), 0)
        header = public_rows[header_index][1]
        data_rows = [values for i, (_, values) in enumerate(public_rows) if i != header_index]
        width = max([len(header), *(len(row) for row in data_rows)], default=1)
        header = (header + [""] * width)[:width]
        lines = [
            "| " + " | ".join(value.replace("|", r"\|").replace("\n", "<br>") for value in header) + " |",
            "| " + " | ".join("---" for _ in range(width)) + " |",
        ]
        for row in data_rows:
            row = (row + [""] * width)[:width]
            lines.append("| " + " | ".join(value.replace("|", r"\|").replace("\n", "<br>") for value in row) + " |")
        return "\n".join(lines)

    def render_inline_sequence(self, nodes: list[Node], current_path: str) -> str:
        return clean_text("".join(self.render_inline(node, current_path) for node in nodes))

    def write_output(self, relative_path: str, contents: str) -> None:
        path = self.public_root / Path(relative_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        write_file(path, contents.rstrip() + "\n", overwrite=ARGS.overwrite)


def infer_language(node: Node, code: str) -> str:
    class_value = " ".join(str(value or "") for child in walk(node) for value in child.attrs.values())
    match = re.search(r"(?:language|lang)[-_ ]([a-z0-9+#.-]+)", class_value, re.IGNORECASE)
    if match:
        return match.group(1).lower()
    stripped = code.strip()
    if not stripped:
        return "text"
    try:
        json.loads(stripped)
        return "json"
    except (ValueError, TypeError):
        pass
    first = stripped.splitlines()[0].strip()
    if re.match(r"^(select|with|insert|update|delete|create|alter|drop|begin|commit|--)\b", first, re.I):
        return "sql"
    if re.match(r"^(curl\s|#!.*(?:bash|sh)|\$ |export\s+\w+=)", first):
        return "bash"
    if re.match(r"^(GET|POST|PUT|PATCH|DELETE)\s+/\S+|^HTTP/\d", first, re.I):
        return "http"
    if re.match(r"^[\w.-]+:\s", first) and not re.match(r"^(from|class|def|async)\s", first):
        return "yaml"
    if re.match(r"^(from\s+\w+|import\s+\w+|def\s+\w+|async\s+def\s+\w+|class\s+\w+|@)", first):
        return "python"
    if re.search(r"\b(SELECT|JOIN|WHERE|INSERT INTO)\b", stripped, re.I):
        return "sql"
    if re.search(r"^\s*(?:\w+\s*=|print\(|return\s|if\s+.+:)", stripped, re.M):
        return "python"
    return "text"


def split_private_svg(raw: str, privacy: PrivacyConfig) -> tuple[str, str]:
    if not raw or not marker_match(raw, privacy):
        return "", raw
    for match in re.finditer(r"<text\b[^>]*>.*?</text\s*>", raw, re.IGNORECASE | re.DOTALL):
        element = match.group(0)
        plain = html.unescape(re.sub(r"<[^>]+>", "", element))
        phrase = re.search(re.escape(privacy.svg_label), plain, re.IGNORECASE)
        if phrase:
            private_text = phrase.group(0)
            replacement = re.sub(
                re.escape(private_text), "", plain, count=1, flags=re.IGNORECASE
            )
            replacement = re.sub(r":\s*,\s*", ": ", replacement)
            replacement = re.sub(r",\s*,", ",", replacement)
            updated = re.sub(r">.*</text\s*>", ">" + html.escape(replacement) + "</text>", element, count=1, flags=re.DOTALL)
            return private_text, raw.replace(element, updated, 1)
    raise ValueError("A private marker in an SVG could not be safely separated.")


def make_svg_standalone(raw: str) -> str:
    if not raw:
        raise ValueError("An inline SVG could not be matched to its source markup.")
    match = re.search(r"<svg\b[^>]*>", raw, re.IGNORECASE)
    if not match:
        raise ValueError("An inline SVG has no root element.")
    opening = match.group(0)
    if re.search(r"<style\b", raw, re.IGNORECASE):
        raw = raw[:match.end()] + f"<style>{SVG_WHITE_THEME}</style>" + raw[match.end():]
    else:
        raw = raw[:match.end()] + f"<style>{SVG_WHITE_THEME}</style>" + raw[match.end():]
    if not re.search(r"\bxmlns=", opening, re.IGNORECASE):
        raw = re.sub(r"<svg\b", '<svg xmlns="http://www.w3.org/2000/svg"', raw, count=1, flags=re.IGNORECASE)
    return raw


def write_file(path: Path, contents: str, overwrite: bool = False) -> None:
    if path.exists():
        existing = path.read_text(encoding="utf-8")
        if existing == contents:
            return
        if not overwrite:
            raise FileExistsError(f"Refusing to overwrite existing file: {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(contents, encoding="utf-8", newline="\n")


def choose_source(explicit: str | None) -> Path:
    if explicit:
        path = Path(explicit).resolve()
        if not path.is_file():
            raise FileNotFoundError(f"Source handbook not found: {path}")
        return path
    candidates = [
        WORKSPACE / "source" / "AI-Engineer-Interview-Handbook.html",
        WORKSPACE / "AI-Engineer-Interview-Handbook.html",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    raise FileNotFoundError("Could not find AI-Engineer-Interview-Handbook.html in the workspace.")


def parse_document(source: Path, privacy: PrivacyConfig) -> tuple[Node, list[Section], list[Node], str, dict[int, str]]:
    source_text = source.read_text(encoding="utf-8")
    parser = DocumentParser()
    parser.feed(source_text)
    parser.close()
    sections, h1s = build_sections(parser.root)
    raw_svgs = re.findall(r"<svg\b.*?</svg\s*>", source_text, re.IGNORECASE | re.DOTALL)
    svg_nodes = [node for node in walk(parser.root) if node.tag == "svg"]
    if len(raw_svgs) != len(svg_nodes):
        raise ValueError(f"SVG inventory mismatch: {len(raw_svgs)} raw, {len(svg_nodes)} parsed.")
    raw_svg_by_position = {node.start: raw for node, raw in zip(svg_nodes, raw_svgs)}
    for section in sections:
        assign_destinations([section], privacy)
    return parser.root, sections, h1s, source_text, raw_svg_by_position


def section_text_nodes(section: Section) -> str:
    return clean_text(" ".join(text_content(node) for node in section.nodes))


def topic_front_matter(section: Section, destination: str) -> str:
    part = PurePosixPath(destination).parent.name
    priority = priority_for(section.original_id or "", section.topic_title, section.part_number or 0)
    values = {
        "title": section.topic_title,
        "original_id": section.original_id or "",
        "part": part,
        "priority": priority,
    }
    return (
        "---\n"
        f"title: {json.dumps(values['title'], ensure_ascii=False)}\n"
        f"original_id: {json.dumps(values['original_id'])}\n"
        f"part: {json.dumps(values['part'])}\n"
        f"priority: {values['priority']}\n"
        "status: todo\n"
        "last_verified: \"\"\n"
        "tags: []\n"
        "---\n\n"
    )


def priority_for(original_id: str, title: str, part: int) -> str:
    if part in {1, 2, 3, 5, 10}:
        return "P2" if original_id == "3.10" else "P0"
    if part == 4:
        return "P2" if original_id == "4.4" else "unset"
    if part == 6:
        if original_id in {"6.21", "6.22", "6.23", "6.24", "6.25", "6.26"}:
            return "P1"
        if original_id in {"6.1", "6.2", "6.3", "6.4", "6.5", "6.6", "6.7", "6.8",
                           "6.9", "6.10", "6.11", "6.12", "6.12.1", "6.13"}:
            return "P0"
        if original_id == "6.18":
            return "P2"
        return "unset"
    if part == 7:
        if original_id in {f"7.{number}" for number in range(1, 11)}:
            return "P0"
        if original_id in {"7.11", "7.12", "7.13"}:
            return "P1"
        return "unset"
    if part == 8:
        return "P0" if original_id in {f"8.{number}" for number in range(1, 7)} else (
            "P1" if original_id == "8.10" else "unset"
        )
    if part == 9:
        return "P0" if original_id in {"9.1", "9.2", "9.3", "9.4", "9.5"} else (
            "P1" if original_id == "9.6" else "unset"
        )
    if part == 11:
        return "P0" if original_id in {"11.1", "11.2", "11.3", "11.4", "11.5"} else "unset"
    if part == 12:
        return "P1" if original_id in {"12.6", "12.7"} else (
            "P0" if original_id in {"12.1", "12.1.1", "12.2", "12.3", "12.4", "12.5"} else "unset"
        )
    return "unset"


def find_subheading(section: Section, title: str) -> Node | None:
    wanted = clean_text(title).lower()
    return next(
        (node for root in section.nodes for node in walk(root)
         if node.tag == "h3" and clean_text(text_content(node)).lower() == wanted),
        None,
    )


def nodes_after_subheading(section: Section, heading: Node) -> list[Node]:
    all_nodes = list(walk(section.heading.parent or section.heading))
    candidates = [node for node in all_nodes if node.tag == "h3" and node.start > heading.start]
    next_heading = min((node.start for node in candidates), default=section.content_end)
    return nodes_between(section.heading.parent or section.heading, heading.end, next_heading)


def section_body(renderer: MarkdownRenderer, section: Section, destination: str) -> str:
    return renderer.render_sequence(section.nodes, destination, section)


def section_file_title(section: Section) -> str:
    if section.original_id:
        return section.topic_title
    return section.title


def lab_test_source(group: str, position: int, relative_path: str) -> str:
    imports = (
        "import asyncio\n"
        "import json\n"
        "import sqlite3\n"
        "from pathlib import Path\n"
        "\n"
        "import pytest\n"
        "\n"
        f'LAB_PATH = {relative_path!r}\n'
    )
    tests: dict[tuple[str, int], str] = {
        ("python-backend", 1): """
def test_timed_retry_preserves_metadata_and_handles_sync_and_async(load_lab):
    module = load_lab(LAB_PATH)
    calls = []

    @module.timed_retry(max_attempts=3, base_delay=0)
    def sync_call():
        calls.append("sync")
        if len(calls) < 3:
            raise TimeoutError
        return "done"

    assert sync_call() == "done"
    assert len(calls) == 3
    assert sync_call.__name__ == "sync_call"

    async_calls = []

    @module.timed_retry(max_attempts=2, base_delay=0)
    async def async_call():
        async_calls.append(True)
        if len(async_calls) == 1:
            raise ConnectionError
        return "async done"

    assert asyncio.run(async_call()) == "async done"
    assert len(async_calls) == 2
""",
        ("python-backend", 2): """
def test_jsonl_batches_are_lazy_bounded_and_validate_records(load_lab):
    module = load_lab(LAB_PATH)
    consumed = []

    def lines():
        for line in ('{"id": 1}', "", '{"id": 2}', '{"id": 3}'):
            consumed.append(line)
            yield line

    batches = module.stream_valid_jsonl_batches(lines(), batch_size=2)
    assert consumed == []
    assert next(batches) == [{"id": 1}, {"id": 2}]
    assert len(consumed) == 3
    assert list(batches) == [[{"id": 3}]]
    with pytest.raises(ValueError):
        list(module.stream_valid_jsonl_batches(["[]"]))
    with pytest.raises(ValueError):
        list(module.stream_valid_jsonl_batches([], batch_size=0))
""",
        ("python-backend", 3): """
def test_request_contexts_do_not_share_nested_mutable_state(load_lab):
    module = load_lab(LAB_PATH)
    template = {"messages": [{"role": "system", "content": "base"}]}
    first = module.build_request_context_safe("one", template)
    second = module.build_request_context_safe("two", template)

    first["messages"][0]["content"] = "changed"
    first["tags"].append("seen")
    assert second["messages"][0]["content"] == "base"
    assert second["tags"] == []
    assert template["messages"][0]["content"] == "base"
""",
        ("python-backend", 4): """
def test_tenant_rollup_and_latest_job_queries_avoid_fanout(load_lab):
    module = load_lab(LAB_PATH)
    rollup_sql, latest_sql = module.QUERY.split("\\n-- Part B:", 1)
    latest_sql = latest_sql.split("\\n", 1)[1]
    db = sqlite3.connect(":memory:")
    db.executescript(
        "CREATE TABLE tenants (id INTEGER PRIMARY KEY, name TEXT);"
        "CREATE TABLE documents (id TEXT PRIMARY KEY, tenant_id INTEGER);"
        "CREATE TABLE jobs (id TEXT PRIMARY KEY, doc_id TEXT, status TEXT, created_at TEXT);"
        "INSERT INTO tenants VALUES (1, 'one'), (2, 'empty');"
        "INSERT INTO documents VALUES ('d1', 1), ('d2', 1);"
        "INSERT INTO jobs VALUES "
        "('j1', 'd1', 'COMPLETED', '2025-01-01'), "
        "('j2', 'd1', 'FAILED', '2025-01-01'), "
        "('j3', 'd2', 'COMPLETED', '2025-01-02');"
    )

    assert db.execute(rollup_sql).fetchall() == [(1, "one", 2, 2), (2, "empty", 0, 0)]
    assert sorted(db.execute(latest_sql).fetchall()) == [
        ("j2", "d1", "FAILED", "2025-01-01"),
        ("j3", "d2", "COMPLETED", "2025-01-02"),
    ]
""",
        ("applied-ai", 1): """
def test_bounded_batch_limits_concurrency_and_retries_transient_errors(load_lab, monkeypatch):
    module = load_lab(LAB_PATH)
    original_sleep = asyncio.sleep

    async def no_wait(delay):
        await original_sleep(0)

    monkeypatch.setattr(module.asyncio, "sleep", no_wait)
    monkeypatch.setattr(module.random, "uniform", lambda low, high: low)
    active = 0
    peak = 0
    attempts = {}

    async def worker(item):
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0)
        active -= 1
        attempts[item] = attempts.get(item, 0) + 1
        if item == "retry" and attempts[item] == 1:
            raise module.RetryableLLMError("temporary")
        return item.upper()

    results = asyncio.run(
        module.run_bounded_batch(["a", "retry", "c"], worker, max_concurrency=2, max_retries=1)
    )
    assert results == ["A", "RETRY", "C"]
    assert attempts["retry"] == 2
    assert peak <= 2
""",
        ("applied-ai", 2): """
def test_rrf_deduplicates_each_list_and_breaks_ties_deterministically(load_lab):
    module = load_lab(LAB_PATH)
    tied = module.reciprocal_rank_fusion(
        [[{"chunk_id": "b"}], [{"chunk_id": "a"}]], top_n=2
    )
    assert [item["chunk_id"] for item in tied] == ["a", "b"]

    fused = module.reciprocal_rank_fusion(
        [[{"chunk_id": "x"}, {"chunk_id": "y"}, {"chunk_id": "x"}]],
        top_n=2,
    )
    assert [item["chunk_id"] for item in fused] == ["x", "y"]
    assert fused[0]["rrf_score"] == round(1 / 61, 6)
""",
        ("applied-ai", 3): """
def test_cosine_search_handles_empty_zero_norm_and_large_k(load_lab):
    np = pytest.importorskip("numpy")
    module = load_lab(LAB_PATH)
    matrix = np.array([[1.0, 0.0], [0.0, 0.0], [0.0, 1.0]])

    assert module.top_k_cosine_similarity(np.zeros(2), matrix) == []
    results = module.top_k_cosine_similarity(np.array([1.0, 0.0]), matrix, k=10)
    assert [index for index, _ in results] == [0, 2, 1]
    assert results[0][1] == pytest.approx(1.0)
    assert module.top_k_cosine_similarity(np.ones(2), np.empty((0, 2))) == []
""",
        ("applied-ai", 4): """
def test_dual_bucket_rejects_impossible_reservations_and_tracks_overdraft(load_lab):
    module = load_lab(LAB_PATH)
    limiter = module.DualTokenBucketLimiter(rpm_limit=2, tpm_limit=10)

    with pytest.raises(ValueError):
        asyncio.run(limiter.acquire(11))
    with pytest.raises(ValueError):
        asyncio.run(limiter.acquire(0))

    async def reserve_and_reconcile():
        await limiter.acquire(6)
        await limiter.reconcile(6, 12)

    asyncio.run(reserve_and_reconcile())
    assert limiter.llm_tokens < -1.9
""",
        ("applied-ai", 5): """
def test_chunker_enforces_overlap_inside_the_token_budget(load_lab):
    module = load_lab(LAB_PATH)
    chunks = module.recursive_token_chunker(
        "a b c d\\n\\ne f g h", max_tokens=4, overlap_tokens=2
    )

    assert [chunk["text"] for chunk in chunks] == ["a b c d", "c d e f", "e f g h"]
    assert all(chunk["token_count"] <= 4 for chunk in chunks)
    with pytest.raises(ValueError):
        module.recursive_token_chunker("text", max_tokens=4, overlap_tokens=4)
""",
        ("applied-ai", 6): """
def test_sse_stream_emits_tokens_and_terminal_event(load_lab):
    pytest.importorskip("fastapi")
    module = load_lab(LAB_PATH)

    class Request:
        async def is_disconnected(self):
            return False

    class Stream:
        async def __aiter__(self):
            for token in ("hello", " world"):
                yield token

        async def aclose(self):
            return None

    class Client:
        async def open_stream(self, prompt):
            assert prompt == "question"
            return Stream()

    async def collect():
        return [
            item async for item in module.stream_llm_sse(
                Request(), "question", Client(), "run-1"
            )
        ]

    events = asyncio.run(collect())
    assert json.loads(events[0].split("data: ", 1)[1]) == {
        "run_id": "run-1",
        "delta": "hello",
    }
    assert events[-1].startswith("event: done\\n")
    assert json.loads(events[-1].split("data: ", 1)[1]) == {
        "run_id": "run-1",
        "status": "complete",
    }
""",
        ("applied-ai", 7): """
def test_idempotent_tool_replays_success_and_quarantines_ambiguous_outcomes(load_lab):
    module = load_lab(LAB_PATH)
    store = {}
    calls = []

    async def succeeds(value):
        calls.append(value)
        return {"value": value}

    async def exercise_success():
        first = await module.execute_idempotent_tool(
            "key-1", "lookup", {"value": 4}, store, succeeds
        )
        replay = await module.execute_idempotent_tool(
            "key-1", "lookup", {"value": 4}, store, succeeds
        )
        assert first["_idempotent_replay"] is False
        assert replay["_idempotent_replay"] is True
        assert calls == [4]
        with pytest.raises(module.IdempotencyConflictError):
            await module.execute_idempotent_tool(
                "key-1", "lookup", {"value": 5}, store, succeeds
            )

    asyncio.run(exercise_success())

    async def ambiguous(**kwargs):
        raise TimeoutError("response lost")

    async def exercise_ambiguous():
        with pytest.raises(module.AmbiguousExecutionError):
            await module.execute_idempotent_tool(
                "key-2", "mutate", {"value": 1}, store, ambiguous
            )
        assert store["key-2"]["status"] == "RECONCILIATION_REQUIRED"
        with pytest.raises(module.AmbiguousExecutionError):
            await module.execute_idempotent_tool(
                "key-2", "mutate", {"value": 1}, store, succeeds
            )

    asyncio.run(exercise_ambiguous())
""",
    }
    return imports + tests[(group, position)].strip() + "\n"


def add_page(pages: dict[str, list[str]], path: str, title: str, body: str, level: int = 1) -> None:
    heading = f"{'#' * level} {title}"
    pages.setdefault(path, []).append(heading + ("\n\n" + body.strip() if body.strip() else ""))


def source_marker_rows(
    renderer: MarkdownRenderer,
    section: Section,
    current_path: str,
) -> str:
    return section_body(renderer, section, current_path)


def extract_labs(
    root: Node,
    sections: list[Section],
    renderer: MarkdownRenderer,
    public_root: Path,
    pages: dict[str, list[str]],
) -> tuple[list[str], list[dict[str, str]], dict[str, str]]:
    test_names: list[str] = []
    lab_records: list[dict[str, str]] = []
    test_sources: dict[str, str] = {}
    for section in sections:
        if section.original_id not in {"12.6", "12.7"}:
            continue
        group = "python-backend" if section.original_id == "12.6" else "applied-ai"
        h2_body_start = section.heading.end
        h3s = [
            node for node in walk(section.heading.parent or section.heading)
            if node.tag == "h3" and section.heading.end < node.start < section.content_end
        ]
        if not h3s:
            raise ValueError(f"No drill headings found in section {section.original_id}.")
        preamble_nodes = nodes_between(
            section.heading.parent or section.heading,
            h2_body_start,
            h3s[0].start,
        )
        preamble = renderer.render_sequence(preamble_nodes, "labs/README.md", section)
        if preamble:
            add_page(pages, "labs/README.md", section.title, preamble, level=2)
        for position, heading in enumerate(h3s, 1):
            end = min(
                [node.start for node in h3s if node.start > heading.start]
                + [section.content_end]
            )
            code_node = next(
                (node for node in walk(section.heading.parent or section.heading)
                 if node.tag == "pre" and heading.end <= node.start < end),
                None,
            )
            slug = file_slug(clean_text(text_content(heading)))
            module_name = f"f{position}_{slug.replace('-', '_')}" if group == "python-backend" else f"{position:02d}_{slug.replace('-', '_')}"
            file_path = f"labs/{group}/{module_name}.py"
            test_name = f"test_{module_name}.py"
            test_names.append(test_name)
            test_sources[test_name] = lab_test_source(
                group,
                position,
                file_path.removeprefix("labs/"),
            )
            if code_node:
                code = text_content(code_node)
                language = infer_language(code_node, code)
                if language == "sql":
                    source_code = '"""' + clean_text(text_content(heading)).replace('"""', r'\"\"\"') + '."""\n\nQUERY = r"""' + code.rstrip() + '"""\n'
                else:
                    source_code = code
            else:
                raise ValueError(f"No code block found for lab drill: {text_content(heading)}")
            renderer.code_blocks += 1
            body_nodes = nodes_between(
                section.heading.parent or section.heading,
                heading.end,
                end,
            )
            descriptions = []
            for node in semantic_blocks(body_nodes):
                if node.tag == "pre":
                    continue
                text = clean_text(text_content(node))
                if text:
                    descriptions.append(text)
            if descriptions:
                doc = "\n".join(descriptions).replace('"""', r'\"\"\"')
                if not source_code.lstrip().startswith(('"""', "'''")):
                    source_code = f'"""{doc}"""\n\n{source_code}'
            write_file(public_root / file_path, source_code, overwrite=ARGS.overwrite)
            record = {
                "part": section.original_id,
                "title": clean_text(text_content(heading)),
                "file": file_path,
                "test": test_name,
            }
            lab_records.append(record)
    return test_names, lab_records, test_sources


def split_revision_questions(
    section: Section,
    renderer: MarkdownRenderer,
    pages: dict[str, list[str]],
) -> None:
    title = section.title
    entries = [node for node in walk(section.heading.parent or section.heading)
               if node.tag == "li" and section.heading.end <= node.start < section.content_end]
    groups = renderer.revision_question_groups(section, entries)

    seen: set[int] = set()
    for destination, numbers in groups.items():
        items = []
        is_private = destination.startswith("../")
        actual_destination = destination[3:] if is_private else destination
        renderer_path = f"private/{actual_destination}" if is_private else actual_destination
        for index, entry in enumerate(entries, 1):
            if index not in numbers:
                continue
            seen.add(index)
            content = renderer.render_sequence(entry.children, renderer_path, section).strip()
            items.append(f"{renderer.anchor_html(entry)}{index}. {content}")
        if items:
            add_page(pages, actual_destination, title, "\n\n".join(items), level=2)
    if seen != set(range(1, len(entries) + 1)):
        raise ValueError(f"Revision question mapping incomplete for {title}: {sorted(set(range(1, len(entries)+1)) - seen)}")


def intro_readme_content(sections: list[Section], renderer: MarkdownRenderer) -> str:
    parts = []
    for section in sections:
        if section.part_number is None and section.title.lower().startswith("🧭 start here"):
            body = section_body(renderer, section, "README.md")
            if body:
                parts.append(f"## How to use this repo\n\n### {section.title}\n\n{body}")
        elif section.part_number is None and section.title.lower() == "interview priority map":
            body = section_body(renderer, section, "README.md")
            parts.append(f"## Interview Priority Map\n\n{body}")
    return "\n\n".join(parts)


def visible_source_word_count(root: Node) -> int:
    words = []

    def visit(node: Node) -> None:
        if node.tag in SKIP_TAGS:
            return
        class_names = str(node.attrs.get("class") or "").lower()
        if any(token in class_names for token in (
            "progress", "review-control", "due-review", "toolbar",
            "sidebar", "modal", "localtoc", "storage-warning",
        )):
            return
        if node.tag in {"p", "div"} and re.match(
            r"PAGE\s+\d+\s*[·|]", clean_text(text_content(node)), re.IGNORECASE
        ):
            return
        if node.tag == "#text":
            words.extend(re.findall(r"[\w]+(?:['’-][\w]+)*", node.data, re.UNICODE))
            return
        if node.tag == "svg":
            words.extend(re.findall(r"[\w]+(?:['’-][\w]+)*", text_content(node), re.UNICODE))
            return
        for child in node.children:
            visit(child)

    visit(root)
    return len(words)


def markdown_word_count(public_root: Path, private_root: Path) -> int:
    count = 0
    for root in (public_root, private_root):
        for path in root.rglob("*.md"):
            if path.name in {"README.md", "PROGRESS.md"}:
                continue
            text = path.read_text(encoding="utf-8")
            text = re.sub(r"\A---\s*\n.*?\n---\s*\n", "", text, flags=re.DOTALL)
            text = re.sub(r"```[^\n]*\n(.*?)```", lambda match: match.group(1), text, flags=re.DOTALL)
            text = re.sub(r"!?\[([^\]]*)\]\([^)]+\)", r"\1", text)
            text = re.sub(r"<[^>]+>", " ", text)
            count += len(re.findall(r"[\w]+(?:['’-][\w]+)*", text, re.UNICODE))
    return count


def markdown_source_word_count(root: Node, sections: list[Section], h1s: list[Node]) -> int:
    excluded_ranges = []
    for section in sections:
        title = section.title.lower()
        if (
            title in {"master index", "interview priority map", "hands-on practice checklist"}
            or (section.part_number == 5 and title == "operational rehearsal")
            or (section.part_number == 12 and section.original_id in {"12.6", "12.7"})
        ):
            excluded_ranges.append((section.heading.start, section.content_end))
    for heading in h1s:
        title = clean_text(text_content(heading))
        match = re.match(r"Part\s+(\d+)\s*[—-]", title)
        if not match or int(match.group(1)) <= 11:
            end = min(
                (section.heading.start for section in sections if section.heading.start > heading.start),
                default=heading.end,
            )
            excluded_ranges.append((heading.start, end))

    words = 0

    def visit(node: Node) -> None:
        nonlocal words
        if node.tag in SKIP_TAGS or node.tag == "svg":
            return
        class_names = str(node.attrs.get("class") or "").lower()
        if any(token in class_names for token in (
            "progress", "review-control", "due-review", "toolbar",
            "sidebar", "modal", "localtoc", "storage-warning",
            "page-number", "page-footer",
        )):
            return
        if node.tag in {"p", "div"} and re.match(
            r"PAGE\s+\d+\s*[·|]", clean_text(text_content(node)), re.IGNORECASE
        ):
            return
        if any(start <= node.start < end for start, end in excluded_ranges):
            return
        if node.tag == "#text":
            words += len(re.findall(r"[\w]+(?:['’-][\w]+)*", node.data, re.UNICODE))
            return
        for child in node.children:
            visit(child)

    visit(root)
    return words


def build_outputs(source: Path, overwrite: bool, privacy: PrivacyConfig) -> dict[str, int]:
    global ARGS
    root, sections, h1s, source_text, raw_svgs = parse_document(source, privacy)
    public_root = WORKSPACE / PUBLIC_NAME
    private_root = WORKSPACE / PRIVATE_NAME
    public_root.mkdir(parents=True, exist_ok=True)
    private_root.mkdir(parents=True, exist_ok=True)
    renderer = MarkdownRenderer(public_root, source_text, raw_svgs, sections, [], root, privacy)
    pages: dict[str, list[str]] = {}
    topic_records: list[dict[str, str]] = []
    part_titles: dict[int, str] = {}
    intro_readme: list[str] = []
    part_intros: dict[str, str] = {}
    private_part_intro = ""
    private_part_title = ""
    final_revision_intro = ""
    final_revision_title = ""
    operational_rehearsal = ""

    overview_paths = {
        1: "docs/01-python/README.md",
        2: "docs/02-backend-fastapi/README.md",
        3: "docs/03-sql-databases/README.md",
        4: "docs/04-redis-caching/README.md",
        5: "docs/05-queues-celery/README.md",
        6: "docs/06-llm-internals-inference/README.md",
        7: "docs/09-rag/README.md",
        8: "docs/10-agents/README.md",
        9: "docs/11-mcp/README.md",
        10: "docs/12-ai-system-design/README.md",
        11: "docs/13-deployment-azure/README.md",
    }
    for heading in h1s:
        match = re.match(r"Part\s+(\d+)\s*[—-]", clean_text(text_content(heading)))
        if not match:
            continue
        part = int(match.group(1))
        next_heading = min(
            (section.heading.start for section in sections if section.heading.start > heading.start),
            default=heading.end,
        )
        intro_nodes = nodes_between(root, heading.end, next_heading)
        intro_nodes = [
            node for node in intro_nodes
            if "localtoc" not in str(node.attrs.get("class") or "").lower()
            and "storage-warning" not in str(node.attrs.get("class") or "").lower()
            and not (
                node.tag == "p"
                and re.match(r"\s*Master Index\s*[·|]", text_content(node), re.IGNORECASE)
            )
        ]
        context = next((section for section in sections if section.part_number == part), None)
        if context is None or not intro_nodes:
            continue
        if part in overview_paths:
            path = overview_paths[part]
            part_intros[path.removesuffix("/README.md")] = renderer.render_sequence(
                intro_nodes, path, context
            )
        elif part == 12:
            private_part_title = clean_text(text_content(heading))
            private_part_intro = renderer.render_sequence(
                intro_nodes, "private/pitch/speaking-and-evidence-rules.md", context
            )
        elif part == 13:
            final_revision_title = clean_text(text_content(heading))
            final_revision_intro = renderer.render_sequence(
                intro_nodes, "docs/99-final-revision/60-minute-revision-route.md", context
            )
            add_page(
                pages,
                "docs/99-final-revision/60-minute-revision-route.md",
                final_revision_title,
                final_revision_intro,
            )

    for section in sections:
        if section.part_number is not None:
            part_titles[section.part_number] = section.part_title
        if section.topic:
            continue
        if section.title.lower() == "master index":
            diagram = next((node for node in walk(section.heading.parent or section.heading)
                            if node.tag == "svg" and section.heading.end <= node.start < section.content_end), None)
            if diagram is not None:
                image = renderer.render_block(diagram, "README.md", section)
                intro_readme.append(f"## End-to-end Applied AI Architecture Map\n\n{image}")
            continue
        if section.part_number == 12 and section.original_id in {"12.6", "12.7"}:
            continue
        if section.part_number == 13 and "questions" in section.title.lower():
            split_revision_questions(section, renderer, pages)
            continue
        if not section.destinations:
            continue
        if section.part_number == 6 and "sources" in section.title.lower():
            citations: dict[str, list[str]] = {
                "docs/06-llm-internals-inference/sources.md": [],
                "docs/07-prompting-and-model-selection/sources.md": [],
                "docs/08-llmops-and-safety/sources.md": [],
            }
            for block in semantic_blocks(section.nodes):
                if block.tag == "ul":
                    citation_nodes = direct_list_items(block)
                elif block.tag == "#text" and not block.data.strip():
                    continue
                else:
                    citation_nodes = [block]
                for citation in citation_nodes:
                    label = clean_text(text_content(citation))
                    if not label or re.match(r"PAGE\s+\d+\s*[·|]", label, re.IGNORECASE):
                        continue
                    if any(name in label.lower() for name in ("deepseek", "reasoning", "thinking")):
                        target = "docs/07-prompting-and-model-selection/sources.md"
                    elif "owasp" in label.lower():
                        target = "docs/08-llmops-and-safety/sources.md"
                    else:
                        target = "docs/06-llm-internals-inference/sources.md"
                    body = renderer.render_sequence(citation.children, target, section)
                    citations[target].append("- " + body)
            for target, entries in citations.items():
                add_page(pages, target, section.title, "\n".join(entries))
            continue

        if section.part_number == 12 and section.original_id == "12.9":
            destination = section.destinations[0][3:]
            body = section_body(renderer, section, f"private/{destination}")
            add_page(pages, destination, section_file_title(section), body)
            continue

        for destination in section.destinations:
            is_private = destination.startswith("../")
            actual_destination = destination[3:] if is_private else destination
            render_path = f"private/{actual_destination}" if is_private else actual_destination
            if section.part_number is None and section.title.lower().startswith("🧭 start here"):
                body = section_body(renderer, section, render_path)
                intro_readme.append(f"## How to use this repo\n\n### {section.title}\n\n{body}")
                continue
            if section.part_number is None and section.title.lower() == "interview priority map":
                body = section_body(renderer, section, render_path)
                intro_readme.append(f"## Interview Priority Map\n\n{body}")
                continue
            if section.part_number == 5 and section.title.lower() == "operational rehearsal":
                operational_rehearsal = section_body(renderer, section, render_path)
                continue
            body = section_body(renderer, section, render_path)
            add_page(
                pages,
                actual_destination,
                section_file_title(section),
                body,
                level=2 if (
                    actual_destination.endswith("revision.md")
                    or section.title.lower().startswith("python and backend rapid revision")
                ) else 1,
            )

    # Render public topics once with source headings and metadata.
    for section in sections:
        if not section.topic or not section.destinations:
            continue
        destination = section.destinations[0]
        body = section_body(renderer, section, destination)
        front = topic_front_matter(section, destination)
        pages[destination] = [front + f"# {section.topic_title}\n\n{body}".rstrip()]
        topic_records.append({
            "part": str(section.part_number),
            "folder": str(PurePosixPath(destination).parent),
            "file": PurePosixPath(destination).name,
            "title": section.topic_title,
            "priority": priority_for(section.original_id or "", section.topic_title, section.part_number or 0),
            "takeaway": extract_takeaway(section, renderer, destination),
        })

    test_names, lab_records, test_sources = extract_labs(root, sections, renderer, public_root, pages)

    # Part overviews are generated from each topic's source Key takeaway section.
    folders = sorted({record["folder"] for record in topic_records})
    for folder in folders:
        records = [record for record in topic_records if record["folder"] == folder]
        part = int(records[0]["part"])
        if part == 6:
            title = {
                "docs/06-llm-internals-inference": "Part 6 — LLM Internals and Inference",
                "docs/07-prompting-and-model-selection": "Part 6 — Prompting and Model Selection",
                "docs/08-llmops-and-safety": "Part 6 — LLMOps and Safety",
            }[folder]
        else:
            title = part_titles[part]
        entries = [f"# {title}", "", "## Topics", ""]
        intro = part_intros.get(folder, "")
        if intro:
            entries = [f"# {title}", "", "## About this part", "", intro, "", "## Topics", ""]
        for record in records:
            link = f"[{record['title']}]({record['file']})"
            entries.append(f"- {link}" + (f" — {record['takeaway']}" if record["takeaway"] else ""))
        if folder == "docs/05-queues-celery" and operational_rehearsal:
            entries.extend(["", "## Operational rehearsal", "", operational_rehearsal])
        pages[f"{folder}/README.md"] = ["\n".join(entries)]

    # Preserve extracted private passages in an already-required private source file.
    if renderer.private_excerpts:
        private_source = f"{PRIVATE_NAME}/project-evidence/sources.md"
        excerpts = ["## Excerpts retained privately"]
        for heading, content in renderer.private_excerpts:
            excerpts.append(f"### From {heading}\n\n{content.strip()}")
        pages.setdefault(private_source, []).append("\n\n".join(excerpts))

    # Required public files and navigation.
    part_links = []
    for part in range(1, 14):
        folder = {
            1: "01-python", 2: "02-backend-fastapi", 3: "03-sql-databases",
            4: "04-redis-caching", 5: "05-queues-celery",
            7: "09-rag", 8: "10-agents", 9: "11-mcp",
            10: "12-ai-system-design", 11: "13-deployment-azure",
        }.get(part)
        if part == 6:
            part_links.extend([
                "- [Part 6: LLM internals and inference](docs/06-llm-internals-inference/README.md)",
                "- [Part 6: Prompting and model selection](docs/07-prompting-and-model-selection/README.md)",
                "- [Part 6: LLMOps and safety](docs/08-llmops-and-safety/README.md)",
            ])
        elif folder:
            part_links.append(f"- [Part {part}: {part_titles.get(part, folder)}](docs/{folder}/README.md)")
    part_links.extend([
        "- [Final revision](docs/99-final-revision/60-minute-revision-route.md)",
        "- [Hands-on labs](labs/README.md)",
    ])
    readme = (
        "# AI Engineer Interview Handbook\n\n"
        "A topic-by-topic Markdown study guide converted from the original interview handbook.\n\n"
        + "\n\n".join(intro_readme)
        + "\n\n## Parts\n\n"
        + "\n".join(part_links)
        + "\n\n## Conversion\n\n"
        + "Recreating the handbook requires the source HTML and a local privacy configuration. "
        + "Run `python tools\\convert_handbook.py --help` for details.\n"
    )
    write_file(public_root / "README.md", readme, overwrite=overwrite)
    private_readme = (
        "# Private Interview Preparation\n\n"
        "Personal pitch, project evidence, behavioral stories, and private revision prompts. "
        "Keep this repository separate from the public study handbook.\n"
    )
    write_file(
        private_root / "README.md",
        private_readme,
        overwrite=overwrite,
    )
    write_file(private_root / "mock-interviews" / ".gitkeep", "", overwrite=overwrite)
    write_file(private_root / "companies" / ".gitkeep", "", overwrite=overwrite)
    write_file(
        private_root / "companies" / "README.md",
        "# Company preparation\n\nCreate one folder per company for role notes, interview rounds, and tailored questions.\n",
        overwrite=overwrite,
    )
    write_file(
        public_root / ".gitignore",
        "__pycache__/\n.pytest_cache/\n.venv/\nsite/\n",
        overwrite=overwrite,
    )
    write_file(public_root / "labs" / "requirements.txt", "pytest\nnumpy\nfastapi\n", overwrite=overwrite)
    template = (
        "---\n"
        'title: ""\n'
        'original_id: ""\n'
        'part: ""\n'
        "priority: unset\n"
        "status: todo\n"
        'last_verified: ""\n'
        "tags: []\n"
        "---\n\n"
        "# \n\n"
        + "\n\n".join(f"## {heading}" for heading in (
            "Interview question", "Key takeaway", "Concept", "How it works",
            "Example", "Strong answer", "Failure modes", "Trade-offs",
            "Follow-up questions",
        ))
        + "\n"
    )
    write_file(public_root / "templates" / "topic.md", template, overwrite=overwrite)

    # Every public topic folder has its revision and sources pages.
    for folder in folders:
        pages.setdefault(f"{folder}/revision.md", ["# Rapid revision"])
        pages.setdefault(f"{folder}/sources.md", ["# Sources"])
    topic_part_links = []
    for folder in folders:
        folder_name = folder.removeprefix("docs/")
        topic_part_links.append((folder_name, folder))
    docs_start_pages = sorted(
        path for path in pages
        if path.startswith("docs/00-start-here/") and path.endswith(".md")
    )
    nav = [
        "site_name: AI Engineer Interview Handbook",
        "docs_dir: docs",
        "nav:",
        '  - Home: "00-start-here/how-to-study.md"',
        "  - Start here:",
    ]
    for path in docs_start_pages:
        nav.append(f'      - "{PurePosixPath(path).stem.replace("-", " ").title()}": "{path.removeprefix("docs/")}"')
    for folder_name, folder in topic_part_links:
        nav.append(f'  - "{folder_name}":')
        nav.append(f'      - Overview: "{folder.removeprefix("docs/")}/README.md"')
        for record in [item for item in topic_records if item["folder"] == folder]:
            nav.append(f'      - "{record["title"]}": "{folder.removeprefix("docs/")}/{record["file"]}"')
        for special in ("revision.md", "sources.md"):
            nav.append(f'      - "{special[:-3].title()}": "{folder.removeprefix("docs/")}/{special}"')
    nav.extend([
        "  - Final revision:",
        '      - Route: "99-final-revision/60-minute-revision-route.md"',
        '      - External resources: "99-final-revision/external-resources.md"',
    ])
    write_file(public_root / "mkdocs.yml", "\n".join(nav) + "\n", overwrite=overwrite)

    progress = ["# Progress", ""]
    for part in sorted({record["part"] for record in topic_records}, key=int):
        progress.extend([f"## Part {part}", ""])
        for record in [item for item in topic_records if item["part"] == part]:
            relative = f"{record['folder']}/{record['file']}"
            progress.append(f"- [ ] [{record['title']}]({relative}) — {record['priority']}")
        progress.append("")
    write_file(public_root / "PROGRESS.md", "\n".join(progress).rstrip() + "\n", overwrite=overwrite)

    write_file(
        public_root / "labs" / "requirements.txt",
        "pytest\nnumpy\nfastapi\n",
        overwrite=overwrite,
    )
    test_fixture = '''from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import pytest


@pytest.fixture
def load_lab():
    def load(relative_path: str):
        path = Path(__file__).resolve().parents[1] / relative_path
        name = "lab_" + path.stem
        spec = spec_from_file_location(name, path)
        if spec is None or spec.loader is None:
            raise ImportError(f"Unable to load lab module: {path}")
        module = module_from_spec(spec)
        sys.modules[name] = module
        spec.loader.exec_module(module)
        return module

    return load
'''
    write_file(public_root / "labs" / "tests" / "conftest.py", test_fixture, overwrite=overwrite)
    for test_name in test_names:
        write_file(
            public_root / "labs" / "tests" / test_name,
            test_sources[test_name],
            overwrite=overwrite,
        )
    if not test_names or len(lab_records) != 11:
        raise ValueError(f"Expected 11 lab drills, found {len(lab_records)}.")

    if private_part_intro:
        add_page(
        pages,
        f"{PRIVATE_NAME}/pitch/speaking-and-evidence-rules.md",
        private_part_title,
        private_part_intro,
        )

    # Write assembled Markdown to the correct repository without replacing unapproved files.
    for relative, fragments in pages.items():
        contents = "\n\n".join(fragment.strip() for fragment in fragments if fragment.strip())
        if relative.startswith(f"{PRIVATE_NAME}/"):
            target = private_root / relative.removeprefix(f"{PRIVATE_NAME}/")
        else:
            target = public_root / relative
        write_file(target, contents.rstrip() + "\n", overwrite=overwrite)

    # MkDocs paths are relative to docs_dir; the folders mirror the displayed navigation.
    # The first Home page and final-revision pages are included in the docs tree.
    public_topic_folders = sorted({record["folder"] for record in topic_records})
    for folder in public_topic_folders:
        for required in ("README.md", "revision.md", "sources.md"):
            path = public_root / folder / required
            if not path.exists():
                write_file(path, f"# {required[:-3].title()}\n", overwrite=overwrite)
    for folder in ("docs/99-final-revision",):
        (public_root / folder).mkdir(parents=True, exist_ok=True)
    (public_root / "docs" / "00-start-here").mkdir(parents=True, exist_ok=True)

    return {
        "h1": len(h1s),
        "h2": len(sections),
        "topics": len(topic_records),
        "svg": len(raw_svgs),
        "code_blocks": renderer.code_blocks,
        "raw_html_tables": renderer.raw_html_tables,
        "private_excerpts": len(renderer.private_excerpts),
        "labs": len(lab_records),
        "source_words": visible_source_word_count(root),
        "markdown_source_words": markdown_source_word_count(root, sections, h1s),
        "markdown_words": markdown_word_count(public_root, private_root),
    }


def extract_takeaway(section: Section, renderer: MarkdownRenderer, destination: str) -> str:
    heading = find_subheading(section, "Key takeaway")
    if not heading:
        return ""
    body_nodes = nodes_after_subheading(section, heading)
    rendered = renderer.render_sequence(body_nodes, destination, section)
    return clean_text(re.sub(r"[#>*_`]", "", rendered))


def main() -> int:
    global ARGS
    parser = argparse.ArgumentParser(description="Convert the interview handbook into public and private Markdown repositories.")
    parser.add_argument("--source", help="HTML source path; defaults to source\\... then the workspace-root HTML.")
    parser.add_argument(
        "--privacy-config",
        type=Path,
        default=WORKSPACE / PRIVATE_NAME / "conversion-privacy.json",
        help="Path to the local private routing configuration.",
    )
    parser.add_argument("--overwrite", action="store_true", help="Overwrite generated output files that already exist.")
    ARGS = parser.parse_args()
    source = choose_source(ARGS.source)
    privacy = load_privacy_config(ARGS.privacy_config)
    stats = build_outputs(source, ARGS.overwrite, privacy)
    print(f"✅ Converted {source} — {PUBLIC_NAME}/ and {PRIVATE_NAME}/")
    for key, value in stats.items():
        print(f"{key}: {value}")
    if stats["markdown_words"] < stats["markdown_source_words"] * 0.98:
        print(
            f"WARNING: Markdown word count {stats['markdown_words']} is below "
            f"98% of Markdown-mapped source words {stats['markdown_source_words']}.",
            file=sys.stderr,
        )
    return 0


ARGS: argparse.Namespace


if __name__ == "__main__":
    raise SystemExit(main())
