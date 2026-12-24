#!/usr/bin/env python3
"""List requirements by area and category from the RDCT database."""
from __future__ import annotations

import argparse
import csv
import io
import json
import os
import shutil
import sqlite3
import sys
import textwrap
from collections import defaultdict
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c


def load_rows(db_path: Path) -> list[dict]:
    if not db_path.is_file():
        raise SystemExit(
            f"database missing: {db_path}; run cmake --build build --target rdct_db"
        )
    try:
        connection = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    except sqlite3.Error as exc:
        raise SystemExit(f"database error: {exc}") from exc
    try:
        rows = connection.execute(
            "SELECT id, tier, type, ears_pattern, statement, verification_method, "
            "verification_criteria, record_json FROM requirements ORDER BY id"
        ).fetchall()
        edge_rows = connection.execute(
            "SELECT src_id, relation, dst_id FROM edges"
        ).fetchall()
    except sqlite3.Error as exc:
        raise SystemExit(f"database error: {exc}") from exc
    finally:
        connection.close()
    outgoing: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    incoming: dict[str, dict[str, list[str]]] = defaultdict(lambda: defaultdict(list))
    for src, relation, dst in edge_rows:
        outgoing[str(src)][str(relation)].append(str(dst))
        incoming[str(dst)][str(relation)].append(str(src))
    out: list[dict] = []
    for (rid, tier, rtype, ears, statement, vmethod, vcriteria, record_json) in rows:
        try:
            record = json.loads(record_json or "{}")
        except json.JSONDecodeError as exc:
            raise SystemExit(f"invalid record_json for {rid}: {exc}") from exc
        stored = record.get("relationships") or {}
        relationships = {}
        for key in ("satisfies", "decomposes_to", "derived_from", "usecases", "verified_by"):
            values = set(outgoing.get(str(rid), {}).get(key, [])) | set(stored.get(key) or [])
            relationships[key] = sorted(values)
        verification = record.get("verification") or {}
        link_names = {
            "specifies": "design_views",
            "enforced_by": "design_rationale",
            "satisfies_requirements": "satisfied_by_use_cases",
        }
        database_links = {}
        for relation, sources in sorted(incoming.get(str(rid), {}).items()):
            if relation in relationships:
                continue
            name = link_names.get(relation, relation)
            database_links[name] = sorted(set(sources))
        out.append({
            "id": str(rid),
            "area": str(record.get("area") or "unknown"),
            "category": str(record.get("component") or "unknown"),
            "source_file": str(record.get("_file") or ""),
            "statement": str(statement or ""),
            "tier": str(tier or record.get("tier") or ""),
            "type": str(rtype or record.get("type") or ""),
            "ears_pattern": str(ears or record.get("ears_pattern") or ""),
            "document": bool(record.get("document", False)),
            "verification": {
                "method": str(vmethod or verification.get("method") or ""),
                "criteria": str(vcriteria or verification.get("criteria") or ""),
                "deciding": str(verification.get("deciding") or ""),
            },
            "relationships": relationships,
            "database_links": database_links,
        })
    out.sort(key=lambda row: (row["area"], row["category"], row["id"]))
    return out


def load_taxonomy(db_path: Path) -> dict:
    if not db_path.is_file():
        raise SystemExit(
            f"database missing: {db_path}; run cmake --build build --target rdct_db"
        )
    try:
        connection = sqlite3.connect(f"file:{db_path}?mode=ro", uri=True)
    except sqlite3.Error as exc:
        raise SystemExit(f"database error: {exc}") from exc
    try:
        hierarchy = [
            {
                "name": row[0],
                "rank": row[1],
                "brief": row[2] or "",
                "detail": row[3] or "",
            }
            for row in connection.execute(
                "SELECT id, rank, brief, detail FROM hierarchy_levels ORDER BY rank"
            )
        ]
        areas = {
            row[0]: {"brief": row[1] or "", "detail": row[2] or ""}
            for row in connection.execute(
                "SELECT id, brief, detail FROM areas ORDER BY id"
            )
        }
        categories = {
            f"{row[0]}/{row[1]}": {
                "area": row[0],
                "category": row[1],
                "brief": row[2] or "",
                "detail": row[3] or "",
            }
            for row in connection.execute(
                "SELECT area, category, brief, detail FROM categories ORDER BY area, category"
            )
        }
    except sqlite3.Error as exc:
        raise SystemExit(
            f"database taxonomy error: {exc}; run cmake --build build --target rdct_db"
        ) from exc
    finally:
        connection.close()
    return {"hierarchy": hierarchy, "areas": areas, "categories": categories}


def group_rows(rows: list[dict], taxonomy: dict | None = None) -> list[dict]:
    taxonomy = taxonomy or {}
    area_descriptions = taxonomy.get("areas") or {}
    category_descriptions = taxonomy.get("categories") or {}
    areas: dict[str, dict[str, list[dict]]] = defaultdict(lambda: defaultdict(list))
    for row in rows:
        areas[row["area"]][row["category"]].append(row)
    groups = []
    for area in sorted(areas):
        categories = []
        for category in sorted(areas[area]):
            items = areas[area][category]
            description = category_descriptions.get(f"{area}/{category}") or {}
            categories.append({
                "category": category,
                "count": len(items),
                "brief": description.get("brief") or "",
                "detail": description.get("detail") or "",
                "requirements": items,
            })
        area_description = area_descriptions.get(area) or {}
        groups.append({
            "area": area,
            "count": sum(category["count"] for category in categories),
            "brief": area_description.get("brief") or "",
            "detail": area_description.get("detail") or "",
            "categories": categories,
        })
    return groups


def _wrapped(prefix: str, text: str, width: int = 100) -> list[str]:
    if not text:
        return []
    return textwrap.wrap(
        str(text),
        width=width,
        initial_indent=prefix,
        subsequent_indent=" " * len(prefix),
        break_long_words=False,
        break_on_hyphens=False,
    ) or []


def render_text(groups: list[dict], total: int, taxonomy: dict | None = None) -> str:
    taxonomy = taxonomy or {}
    lines = [f"Requirements by category ({total} total)"]
    hierarchy = taxonomy.get("hierarchy") or []
    if hierarchy:
        lines.append("")
        lines.append("Hierarchy:")
        for level in hierarchy:
            lines.append(f"  [{level['name']}] level {level['rank']}")
            lines.extend(_wrapped("    brief: ", level.get("brief", "")))
            lines.extend(_wrapped("    detail: ", level.get("detail", "")))
    for area in groups:
        lines.append("")
        lines.append(f"[{area['area']}] {area['count']} requirements")
        lines.extend(_wrapped("  brief: ", area.get("brief", "")))
        lines.extend(_wrapped("  detail: ", area.get("detail", "")))
        for category in area["categories"]:
            lines.append(f"  [{category['category']}] {category['count']} requirements")
            lines.extend(_wrapped("    brief: ", category.get("brief", "")))
            lines.extend(_wrapped("    detail: ", category.get("detail", "")))
            for requirement in category["requirements"]:
                verification = requirement["verification"]
                lines.append(f"    {requirement['id']}")
                lines.append(f"      statement: {requirement['statement']}")
                lines.append(
                    "      schema: "
                    f"tier={requirement['tier']}; type={requirement['type']}; "
                    f"ears_pattern={requirement['ears_pattern']}; "
                    f"document={'yes' if requirement['document'] else 'no'}"
                )
                lines.append(f"      verification.method: {verification['method']}")
                lines.append(f"      verification.criteria: {verification['criteria']}")
                lines.append(f"      verification.deciding: {verification['deciding']}")
                if requirement["source_file"]:
                    lines.append(f"      source_file: {requirement['source_file']}")
                for key, values in requirement["relationships"].items():
                    if values:
                        lines.append(f"      relationships.{key}: " + ", ".join(values))
                for key, values in requirement["database_links"].items():
                    if values:
                        lines.append(f"      database_links.{key}: " + ", ".join(values))
    return "\n".join(lines) + "\n"


def render_brief(groups: list[dict], total: int, taxonomy: dict | None = None) -> str:
    taxonomy = taxonomy or {}
    lines = [f"Requirements ({total} total)"]
    hierarchy = taxonomy.get("hierarchy") or []
    if hierarchy:
        lines.append("")
        lines.append("Hierarchy:")
        for level in hierarchy:
            lines.append(f"  {level['name']}: {level.get('brief', '')}")
    for area in groups:
        lines.append("")
        lines.append(f"━━ {area['area']} ({area['count']} requirements)")
        lines.extend(_wrapped("  ", area.get("brief", "")))
        for category in area["categories"]:
            lines.append("")
            lines.append(
                f"  ▸ {category['category']} ({category['count']} requirements)"
            )
            lines.extend(_wrapped("    ", category.get("brief", "")))
            for requirement in category["requirements"]:
                lines.append(f"    {requirement['id']}: {requirement['statement']}")
    return "\n".join(lines) + "\n"


def _sgr(text: str, enabled: bool, code: str = "") -> str:
    if not enabled or not code:
        return text
    return f"\x1b[{code}m{text}\x1b[0m"


def _terminal_color(mode: str) -> bool:
    if mode == "always":
        return True
    if mode == "never":
        return False
    return sys.stdout.isatty() and not os.environ.get("NO_COLOR")


def render_rich(
    groups: list[dict],
    total: int,
    taxonomy: dict | None = None,
    *,
    width: int | None = None,
    color: bool = True,
) -> str:
    if width is None:
        width = shutil.get_terminal_size((100, 24)).columns
    width = max(60, min(width, 120))
    area_count = len(groups)
    category_count = sum(len(area["categories"]) for area in groups)
    lines: list[str] = []
    title = " Requirements by category "
    lines.append(_sgr(title + (" " * max(0, width - len(title)) if color else ""), color, "1;97;44"))
    lines.append(
        _sgr(
            f"{total} requirements · {area_count} areas · {category_count} categories",
            color,
            "2",
        )
    )
    label_width = 22
    block_width = width - 2
    content_width = width - 4

    def field(label: str, value: str, value_code: str = "") -> None:
        if not value:
            return
        visible_label = label.ljust(label_width) if len(label) < label_width else label + " "
        value_width = max(20, content_width - len(visible_label))
        wrapped = textwrap.wrap(
            str(value),
            width=value_width,
            break_long_words=False,
            break_on_hyphens=False,
        ) or [""]
        prefix = "  " + _sgr("│ ", color, "2;36")
        styled_label = _sgr(visible_label, color, "2;36")
        lines.append(prefix + styled_label + _sgr(wrapped[0], color, value_code))
        for extra in wrapped[1:]:
            lines.append(prefix + " " * len(visible_label) + _sgr(extra, color, value_code))

    def desc(obj: dict, indent: str = "  ") -> None:
        for key in ("brief", "detail"):
            value = obj.get(key) or ""
            if not value:
                continue
            label = key + ": "
            visible = indent + label
            for index, part in enumerate(
                textwrap.wrap(
                    str(value),
                    width=max(20, width - len(visible)),
                    break_long_words=False,
                    break_on_hyphens=False,
                ) or [""]
            ):
                if index == 0:
                    lines.append(indent + _sgr(label, color, "2;36") + part)
                else:
                    lines.append(" " * len(visible) + part)

    hierarchy = (taxonomy or {}).get("hierarchy") or []
    if hierarchy:
        lines.append("")
        heading = "━━ hierarchy "
        lines.append(
            _sgr(heading + "━" * max(0, width - len(heading)), color, "1;36")
        )
        for level in hierarchy:
            lines.append(
                _sgr(
                    f"  ▸ {level['name']} (level {level['rank']})",
                    color,
                    "1;33",
                )
            )
            desc(level, "    ")

    for area in groups:
        lines.append("")
        area_heading = f"━━ {area['area']} ({area['count']} requirements) "
        lines.append(
            _sgr(area_heading + "━" * max(0, width - len(area_heading)), color, "1;36")
        )
        desc(area, "  ")
        for category in area["categories"]:
            lines.append(
                _sgr(
                    f"  ▸ {category['category']} ({category['count']} requirements)",
                    color,
                    "1;33",
                )
            )
            desc(category, "    ")
            for requirement in category["requirements"]:
                rid = requirement["id"]
                top_plain = f"┌─ {rid} "
                top_fill = "─" * max(0, block_width - len(top_plain))
                lines.append(
                    "  "
                    + _sgr("┌─ ", color, "2;36")
                    + _sgr(rid, color, "1;36")
                    + " "
                    + _sgr(top_fill, color, "2;36")
                )
                field("statement", requirement["statement"], "1")
                field("tier", requirement["tier"])
                field("type", requirement["type"])
                field("ears_pattern", requirement["ears_pattern"])
                field("document", "yes" if requirement["document"] else "no")
                verification = requirement["verification"]
                field("verification.method", verification["method"])
                field("verification.criteria", verification["criteria"])
                field("verification.deciding", verification["deciding"], "35")
                field("source_file", requirement["source_file"])
                for key, values in requirement["relationships"].items():
                    if values:
                        field(f"relationship.{key}", ", ".join(values))
                for key, values in requirement["database_links"].items():
                    if values:
                        field(f"link.{key}", ", ".join(values))
                lines.append(
                    "  " + _sgr("└" + "─" * (block_width - 1), color, "2;36")
                )
    return "\n".join(lines) + "\n"


def _md_cell(value: str) -> str:
    return str(value).replace("|", "\\|").replace("\n", " ")


def _relationship_markdown(requirement: dict) -> str:
    parts = []
    for key, values in list(requirement["relationships"].items()) + list(requirement["database_links"].items()):
        if values:
            shown = ", ".join(f"`{_md_cell(value)}`" for value in values)
            parts.append(f"**{key}:** {shown}")
    return "<br>".join(parts) if parts else "-"


def render_markdown(groups: list[dict], total: int, taxonomy: dict | None = None) -> str:
    taxonomy = taxonomy or {}
    lines = ["# Requirements by category", "", f"Total: **{total}** requirements."]
    hierarchy = taxonomy.get("hierarchy") or []
    if hierarchy:
        lines.append("")
        lines.append("## Hierarchy")
        for level in hierarchy:
            lines.append("")
            lines.append(f"### {level['name']} (level {level['rank']})")
            if level.get("brief"):
                lines.append("")
                lines.append(f"**Brief:** {_md_cell(level['brief'])}")
            if level.get("detail"):
                lines.append("")
                lines.append(f"**Detail:** {_md_cell(level['detail'])}")
    for area in groups:
        lines.append("")
        lines.append(f"## {area['area']} ({area['count']} requirements)")
        if area.get("brief"):
            lines.append("")
            lines.append(f"**Brief:** {_md_cell(area['brief'])}")
        if area.get("detail"):
            lines.append("")
            lines.append(f"**Detail:** {_md_cell(area['detail'])}")
        for category in area["categories"]:
            lines.append("")
            lines.append(f"### {category['category']} ({category['count']} requirements)")
            if category.get("brief"):
                lines.append("")
                lines.append(f"**Brief:** {_md_cell(category['brief'])}")
            if category.get("detail"):
                lines.append("")
                lines.append(f"**Detail:** {_md_cell(category['detail'])}")
            lines.append("")
            lines.append("| ID | Tier | Type | EARS pattern | Statement | Verification | Relationships | Document |")
            lines.append("|---|---|---|---|---|---|---|---|")
            for requirement in category["requirements"]:
                verification = requirement["verification"]
                verification_cell = (
                    f"**Method:** {_md_cell(verification['method'])}<br>"
                    f"**Criteria:** {_md_cell(verification['criteria'])}<br>"
                    f"**Deciding:** `{_md_cell(verification['deciding'])}`"
                )
                document = "yes" if requirement["document"] else ""
                lines.append(
                    "| "
                    f"`{_md_cell(requirement['id'])}` | "
                    f"{_md_cell(requirement['tier'])} | "
                    f"{_md_cell(requirement['type'])} | "
                    f"{_md_cell(requirement['ears_pattern'])} | "
                    f"{_md_cell(requirement['statement'])} | "
                    f"{verification_cell} | "
                    f"{_relationship_markdown(requirement)} | "
                    f"{document} |"
                )
    return "\n".join(lines) + "\n"


def render_html(groups: list[dict], total: int, taxonomy: dict | None = None) -> str:
    taxonomy = taxonomy or {}
    area_count = len(groups)
    category_count = sum(len(area["categories"]) for area in groups)
    style = """
:root {
  color-scheme: dark;
  --bg: #0b1120;
  --surface: #111827;
  --ink: #e5edf8;
  --muted: #94a3b8;
  --line: #263347;
  --accent: #7dd3fc;
  --accent-alt: #5eead4;
  --id-bg: #1e3a5f;
  --soft: #172337;
  --shadow: 0 18px 45px rgba(0, 0, 0, 0.45);
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  color: var(--ink);
  background: linear-gradient(180deg, #0f172a 0%, var(--bg) 100%);
  font-family: "Inter", "Segoe UI", system-ui, -apple-system, sans-serif;
  line-height: 1.5;
}
[hidden] { display: none !important; }
.hero {
  padding: 3.25rem clamp(1.25rem, 4vw, 4rem) 2.5rem;
  color: #fff;
  background:
    radial-gradient(circle at 88% 12%, rgba(255,255,255,.12), transparent 28%),
    linear-gradient(135deg, #0a1c2e 0%, #123a5c 55%, #0d5a52 100%);
}
.hero-inner { max-width: 1440px; margin: 0 auto; }
.kicker {
  margin: 0 0 .65rem;
  color: #7dd3fc;
  font-size: .78rem;
  font-weight: 800;
  letter-spacing: .14em;
  text-transform: uppercase;
}
.hero h1 { margin: 0; font-size: clamp(2rem, 5vw, 3.4rem); line-height: 1.05; }
.hero p.lede { max-width: 860px; margin: .9rem 0 0; color: #cfe3fa; font-size: 1.05rem; }
.stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: .85rem; margin-top: 1.7rem; }
.stat {
  padding: .85rem 1rem;
  border: 1px solid rgba(148, 163, 184, .22);
  border-radius: 14px;
  background: rgba(15, 23, 42, .55);
  backdrop-filter: blur(6px);
}
.stat .value { display: block; font-size: 1.65rem; font-weight: 800; line-height: 1.1; }
.stat .label { color: #bfdbfe; font-size: .8rem; letter-spacing: .04em; text-transform: uppercase; }
.wrap { max-width: 1440px; margin: 0 auto; padding: 1.5rem clamp(1rem, 3vw, 2rem) 4rem; }
.search-card {
  position: sticky;
  top: .75rem;
  z-index: 10;
  margin: -2.2rem 0 1.35rem;
  padding: 1rem;
  border: 1px solid rgba(38, 51, 71, .95);
  border-radius: 16px;
  background: rgba(17, 24, 39, .94);
  box-shadow: var(--shadow);
  backdrop-filter: blur(12px);
}
.search-row { display: flex; align-items: center; gap: .8rem; flex-wrap: wrap; }
.search-row input {
  flex: 1 1 360px;
  padding: .8rem 1rem;
  border: 1px solid var(--line);
  border-radius: 10px;
  font: inherit;
  color: var(--ink);
  background: #0f172a;
  outline: none;
}
.search-row input::placeholder { color: #64748b; }
.search-row input:focus { border-color: var(--accent); box-shadow: 0 0 0 3px rgba(125, 211, 252, .18); }
.search-meta { color: var(--muted); font-size: .9rem; white-space: nowrap; }
.toc { display: flex; flex-wrap: wrap; gap: .5rem; margin: 0 0 1.75rem; padding: 0; list-style: none; }
.toc a {
  display: inline-flex;
  align-items: center;
  gap: .4rem;
  padding: .42rem .72rem;
  border: 1px solid var(--line);
  border-radius: 999px;
  color: var(--ink);
  background: var(--surface);
  font-size: .84rem;
  font-weight: 650;
  text-decoration: none;
}
.toc a:hover { border-color: var(--accent); color: var(--accent); }
.toc .pill { padding: .08rem .4rem; border-radius: 999px; background: var(--id-bg); color: var(--accent); font-size: .74rem; }
.area {
  margin: 0 0 1.6rem;
  border: 1px solid var(--line);
  border-radius: 18px;
  background: var(--surface);
  box-shadow: var(--shadow);
  overflow: hidden;
}
.area-head {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: .45rem;
  padding: 1.15rem 1.35rem;
  border-bottom: 1px solid var(--line);
  background: linear-gradient(180deg, #162033 0%, #121b2c 100%);
}
.area-title { display: flex; align-items: baseline; justify-content: space-between; gap: 1rem; }
.area-head h2 { margin: 0; font-size: 1.35rem; letter-spacing: -.01em; }
.area-head .meta { color: var(--muted); font-size: .88rem; white-space: nowrap; }
.area-brief { margin: 0; color: #cbd5e1; font-size: .92rem; }
.area-detail { margin: 0; color: var(--muted); font-size: .84rem; line-height: 1.55; }
.hierarchy { margin: 0 0 1.6rem; }
.hierarchy h2 { margin: 0 0 .8rem; color: #cbd5e1; font-size: 1.15rem; letter-spacing: .01em; }
.level-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: .85rem; }
.level-card { padding: 1rem 1.1rem; border: 1px solid var(--line); border-radius: 14px; background: var(--surface); box-shadow: var(--shadow); }
.level-rank { display: inline-block; padding: .12rem .45rem; border-radius: 999px; background: var(--id-bg); color: var(--accent); font-size: .68rem; font-weight: 750; letter-spacing: .05em; text-transform: uppercase; }
.level-card h3 { margin: .55rem 0 .35rem; font-size: 1.05rem; }
.level-brief { margin: 0 0 .45rem; color: #e2e8f0; font-size: .88rem; font-weight: 600; }
.level-detail { margin: 0; color: var(--muted); font-size: .82rem; line-height: 1.5; }
.categories { padding: .35rem 1rem 1rem; }
details.category { margin: .75rem 0; border: 1px solid var(--line); border-radius: 12px; background: var(--surface); overflow: hidden; }
details.category > summary {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
  padding: .8rem .95rem;
  cursor: pointer;
  list-style: none;
  user-select: none;
  background: #162033;
}
details.category > summary::-webkit-details-marker { display: none; }
details.category > summary::before { content: ">"; margin-right: .45rem; color: var(--accent); font-weight: 800; transition: transform .15s ease; }
details.category[open] > summary::before { transform: rotate(90deg); }
.cat-name { flex: 1; font-weight: 750; }
.category-intro { padding: .8rem .95rem; border-top: 1px solid var(--line); background: #0f172a; }
.category-brief { margin: 0 0 .35rem; color: #cbd5e1; font-size: .86rem; }
.category-detail { margin: 0; color: var(--muted); font-size: .8rem; line-height: 1.5; }
.badge { padding: .16rem .55rem; border-radius: 999px; background: var(--id-bg); color: var(--accent); font-size: .78rem; font-weight: 750; }
.table-wrap { width: 100%; overflow-x: auto; }
table.schema-table { width: 100%; border-collapse: collapse; font-size: .84rem; }
table.schema-table th {
  padding: .58rem .7rem;
  border-top: 1px solid var(--line);
  border-bottom: 1px solid var(--line);
  background: #172235;
  color: #a8b7cc;
  font-size: .72rem;
  letter-spacing: .06em;
  text-align: left;
  text-transform: uppercase;
  white-space: nowrap;
}
table.schema-table td { padding: .62rem .7rem; border-top: 1px solid #1e2a3d; vertical-align: top; }
table.schema-table tbody tr:first-child td { border-top: 0; }
tr.requirement:hover { background: var(--soft); }
.id-cell { min-width: 210px; }
code.req-id {
  display: inline-block;
  max-width: 100%;
  padding: .16rem .45rem;
  border-radius: 6px;
  background: var(--id-bg);
  color: var(--accent);
  font: 600 .78rem/1.45 "SFMono-Regular", Consolas, monospace;
  overflow-wrap: anywhere;
}
.source { margin-top: .3rem; color: var(--muted); font-size: .68rem; overflow-wrap: anywhere; }
.tag { display: inline-block; padding: .14rem .48rem; border: 1px solid var(--line); border-radius: 999px; background: #182338; color: #b6c6db; font-size: .74rem; white-space: nowrap; }
.statement { min-width: 300px; max-width: 520px; color: #e2e8f0; }
.verification { min-width: 270px; }
.verif-method { display: inline-flex; margin-bottom: .3rem; padding: .14rem .48rem; border-radius: 999px; background: #123a35; color: var(--accent-alt); font-size: .72rem; font-weight: 750; }
.criteria { margin: .25rem 0 .35rem; color: #cbd5e1; }
code.deciding { display: inline-block; padding: .12rem .38rem; border-radius: 5px; background: #172235; color: var(--accent); font: 600 .72rem/1.4 "SFMono-Regular", Consolas, monospace; overflow-wrap: anywhere; }
.relationships { min-width: 280px; }
.rel-group { margin: 0 0 .42rem; }
.rel-key { display: block; margin-bottom: .18rem; color: var(--muted); font-size: .68rem; font-weight: 750; letter-spacing: .04em; text-transform: uppercase; }
.chips { display: flex; flex-wrap: wrap; gap: .25rem; }
.chips code { padding: .1rem .34rem; border-radius: 5px; background: #1c2a42; color: #c7d6ea; font: 600 .69rem/1.4 "SFMono-Regular", Consolas, monospace; overflow-wrap: anywhere; }
.document { min-width: 82px; color: var(--muted); }
.doc-yes { display: inline-block; padding: .12rem .45rem; border-radius: 999px; background: #3b2f0b; color: #fcd34d; font-size: .72rem; font-weight: 750; }
footer { max-width: 1440px; margin: 0 auto; padding: 0 1.25rem 2rem; color: var(--muted); font-size: .82rem; }
@media (max-width: 760px) {
  .area-title { flex-direction: column; align-items: flex-start; }
  .search-meta { white-space: normal; }
}
"""
    script = """
const input = document.getElementById('filter');
const meta = document.getElementById('visible-count');
const items = Array.from(document.querySelectorAll('tr.requirement'));
const categories = Array.from(document.querySelectorAll('details.category'));
const areas = Array.from(document.querySelectorAll('section.area'));
const total = items.length;
function update() {
  const query = input.value.trim().toLowerCase();
  let shown = 0;
  items.forEach((item) => {
    const match = !query || item.textContent.toLowerCase().includes(query);
    item.hidden = !match;
    if (match) shown += 1;
  });
  categories.forEach((category) => {
    const any = Array.from(category.querySelectorAll('tr.requirement')).some((item) => !item.hidden);
    category.hidden = !any;
    if (query && any) category.open = true;
  });
  areas.forEach((area) => {
    area.hidden = !Array.from(area.querySelectorAll('tr.requirement')).some((item) => !item.hidden);
  });
  meta.textContent = query ? shown + ' of ' + total + ' requirements match' : total + ' requirements';
}
input.addEventListener('input', update);
update();
"""
    def links_html(requirement: dict) -> str:
        groups_html = []
        for key, values in list(requirement["relationships"].items()) + list(requirement["database_links"].items()):
            if not values:
                continue
            chips = "".join(f"<code>{escape(str(value))}</code>" for value in values)
            groups_html.append(
                f'<div class="rel-group"><span class="rel-key">{escape(key)}</span>'
                f'<div class="chips">{chips}</div></div>'
            )
        return "".join(groups_html) or '<span class="source">none</span>'

    toc = []
    sections = []
    hierarchy_html = ""
    hierarchy = taxonomy.get("hierarchy") or []
    if hierarchy:
        cards = []
        for level in hierarchy:
            cards.append(
                '<article class="level-card">'
                f'<span class="level-rank">Level {escape(str(level["rank"]))}</span>'
                f'<h3>{escape(str(level["name"]))}</h3>'
                f'<p class="level-brief">{escape(level.get("brief") or "")}</p>'
                f'<p class="level-detail">{escape(level.get("detail") or "")}</p>'
                '</article>'
            )
        hierarchy_html = (
            '<section class="hierarchy" aria-label="Requirement hierarchy">'
            '<h2>Requirement hierarchy</h2>'
            '<div class="level-grid">'
            + "".join(cards)
            + '</div></section>\n'
        )
    for area_index, area in enumerate(groups, start=1):
        area_id = f"area-{area_index}"
        area_name = escape(area["area"])
        toc.append(
            f'<li><a href="#{area_id}">{area_name} <span class="pill">{area["count"]}</span></a></li>'
        )
        categories_html = []
        for category in area["categories"]:
            rows_html = []
            for requirement in category["requirements"]:
                verification = requirement["verification"]
                document = (
                    '<span class="doc-yes">yes</span>'
                    if requirement["document"] else "-"
                )
                rows_html.append(
                    '<tr class="requirement">'
                    f'<td class="id-cell"><code class="req-id">{escape(requirement["id"])}</code>'
                    f'<div class="source">{escape(requirement["source_file"])}</div></td>'
                    f'<td><span class="tag">{escape(requirement["tier"])}</span></td>'
                    f'<td><span class="tag">{escape(requirement["type"])}</span></td>'
                    f'<td><span class="tag">{escape(requirement["ears_pattern"])}</span></td>'
                    f'<td class="statement">{escape(requirement["statement"])}</td>'
                    '<td class="verification">'
                    f'<span class="verif-method">{escape(verification["method"])}</span>'
                    f'<p class="criteria">{escape(verification["criteria"])}</p>'
                    f'<code class="deciding">{escape(verification["deciding"])}</code></td>'
                    f'<td class="relationships">{links_html(requirement)}</td>'
                    f'<td class="document">{document}</td>'
                    '</tr>'
                )
            category_intro = ""
            if category.get("brief") or category.get("detail"):
                category_intro = (
                    '<div class="category-intro">'
                    + (
                        f'<p class="category-brief">{escape(category["brief"])}</p>'
                        if category.get("brief") else ""
                    )
                    + (
                        f'<p class="category-detail">{escape(category["detail"])}</p>'
                        if category.get("detail") else ""
                    )
                    + '</div>'
                )
            categories_html.append(
                f'<details class="category" open><summary><span class="cat-name">{escape(category["category"])}</span>'
                f'<span class="badge">{category["count"]}</span></summary>'
                + category_intro
                + '<div class="table-wrap"><table class="schema-table">'
                '<thead><tr><th>ID</th><th>Tier</th><th>Type</th><th>EARS pattern</th>'
                '<th>Statement</th><th>Verification</th><th>Relationships</th><th>Document</th></tr></thead>'
                '<tbody>'
                + "".join(rows_html)
                + '</tbody></table></div></details>'
            )
        area_brief = (
            f'<p class="area-brief">{escape(area["brief"])}</p>'
            if area.get("brief") else ""
        )
        area_detail = (
            f'<p class="area-detail">{escape(area["detail"])}</p>'
            if area.get("detail") else ""
        )
        sections.append(
            f'<section class="area" id="{area_id}">'
            '<div class="area-head">'
            '<div class="area-title">'
            f'<h2>{area_name}</h2>'
            f'<span class="meta">{area["count"]} requirements in {len(area["categories"])} categories</span>'
            '</div>'
            + area_brief
            + area_detail
            + '</div>'
            '<div class="categories">'
            + "".join(categories_html)
            + '</div></section>'
        )
    return (
        '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<meta name="generator" content="tools/rdct/rdct_categories.py">\n'
        '<title>Requirements by Category</title>\n'
        f'<style>{style}</style>\n</head>\n<body>\n'
        '<header class="hero"><div class="hero-inner">\n'
        '<p class="kicker">speedgun-ng RDCT Registry</p>\n'
        '<h1>Requirements by Category</h1>\n'
        '<p class="lede">Every requirement in the RDCT database with its schema fields, verification criteria, deciding case, and relationships, grouped by the requirement hierarchy and area.</p>\n'
        '<div class="stats">'
        f'<div class="stat"><span class="value">{total}</span><span class="label">Requirements</span></div>'
        f'<div class="stat"><span class="value">{area_count}</span><span class="label">Areas</span></div>'
        f'<div class="stat"><span class="value">{category_count}</span><span class="label">Categories</span></div>'
        '</div></div></header>\n'
        '<main class="wrap">\n'
        '<div class="search-card"><div class="search-row">'
        '<input id="filter" type="search" placeholder="Filter by ID, statement, criteria, or relationship" aria-label="Filter requirements">'
        f'<span class="search-meta" id="visible-count">{total} requirements</span>'
        '</div></div>\n'
        '<nav aria-label="Area index"><ul class="toc">'
        + "".join(toc)
        + '</ul></nav>\n'
        + hierarchy_html
        + "\n".join(sections)
        + '\n</main>\n<footer>Generated from the RDCT database by tools/rdct/rdct_categories.py.</footer>\n'
        f'<script>{script}</script>\n</body>\n</html>\n'
    )


def render_csv(rows: list[dict], taxonomy: dict | None = None) -> str:
    taxonomy = taxonomy or {}
    area_descriptions = taxonomy.get("areas") or {}
    category_descriptions = taxonomy.get("categories") or {}
    headers = [
        "area", "area_brief", "area_detail",
        "category", "category_brief", "category_detail",
        "id", "tier", "type", "ears_pattern", "document",
        "statement", "verification_method", "verification_criteria",
        "verification_deciding", "verified_by", "satisfies", "decomposes_to",
        "derived_from", "usecases", "design_views", "design_rationale",
        "satisfied_by_use_cases", "source_file",
    ]
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(headers)
    for row in rows:
        verification = row["verification"]
        rel = row["relationships"]
        links = row["database_links"]
        area_info = area_descriptions.get(row["area"]) or {}
        category_info = category_descriptions.get(
            f"{row['area']}/{row['category']}"
        ) or {}
        writer.writerow([
            row["area"], area_info.get("brief", ""), area_info.get("detail", ""),
            row["category"], category_info.get("brief", ""),
            category_info.get("detail", ""),
            row["id"], row["tier"], row["type"],
            row["ears_pattern"], "yes" if row["document"] else "",
            row["statement"], verification["method"], verification["criteria"],
            verification["deciding"],
            ";".join(rel.get("verified_by", [])),
            ";".join(rel.get("satisfies", [])),
            ";".join(rel.get("decomposes_to", [])),
            ";".join(rel.get("derived_from", [])),
            ";".join(rel.get("usecases", [])),
            ";".join(links.get("design_views", [])),
            ";".join(links.get("design_rationale", [])),
            ";".join(links.get("satisfied_by_use_cases", [])),
            row["source_file"],
        ])
    return buffer.getvalue()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--format",
        choices=("text", "brief", "markdown", "rich", "html", "json", "csv"),
        default="markdown",
    )
    parser.add_argument(
        "--color",
        choices=("auto", "always", "never"),
        default="auto",
        help="terminal color for the rich format",
    )
    parser.add_argument("--out", default=None, help="write the report to this path")
    args = parser.parse_args(argv)
    rows = load_rows(c.BUILD_DB)
    taxonomy = load_taxonomy(c.BUILD_DB)
    groups = group_rows(rows, taxonomy)
    if args.format == "json":
        text = json.dumps(
            {
                "total": len(rows),
                "hierarchy": taxonomy.get("hierarchy") or [],
                "areas": groups,
            },
            indent=2,
        ) + "\n"
    elif args.format == "csv":
        text = render_csv(rows, taxonomy)
    elif args.format == "text":
        text = render_text(groups, len(rows), taxonomy)
    elif args.format == "brief":
        text = render_brief(groups, len(rows), taxonomy)
    elif args.format == "rich":
        text = render_rich(
            groups, len(rows), taxonomy, color=_terminal_color(args.color)
        )
    elif args.format == "html":
        text = render_html(groups, len(rows), taxonomy)
    else:
        text = render_markdown(groups, len(rows), taxonomy)
    if args.out:
        path = Path(args.out)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    try:
        sys.stdout.write(text)
    except BrokenPipeError:
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
