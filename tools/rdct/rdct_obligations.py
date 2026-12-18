#!/usr/bin/env python3
"""Compare every master obligation unit with the current requirement store."""
from __future__ import annotations

import argparse
import importlib.util
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rdct_common as c

ROOT = c.ROOT
MASTER = ROOT / "specs" / "055-rdct-upgrade" / "master-obligations.yaml"
LEDGER = ROOT / "specs" / "055-rdct-upgrade" / "obligation-ledger.yaml"
DECISIONS = ROOT / "specs" / "055-rdct-upgrade" / "obligation-decisions.yaml"
SUPERSEDED = ROOT / "specs" / "055-rdct-upgrade" / "superseded.md"
PROCESS = ROOT / "specs" / "055-rdct-upgrade" / "process-requirements.yaml"
MATCHES = {"exact", "semantic", "superseded", "manual", "allowed-process"}
FUNCTION_WORDS = set("""the a an and or of to in on for by with from as is are be it its this that shall not no every each any one two three new old after before when where which who whom whose what how than then so such same other more most only also into over under above below between within without via per through beside besides them their they does did doing done been being itself themselves whatever whichever whoever ones one""".split())
ACTORS = set("""system repository project tree library code tool program implementation codebase product speedgun requirement requirements record records row rows entry entries item items""".split())
QUALIFIERS = set("""exact exactly same only also just very often always never full fully whole all any each every per plus both either neither another other others such already once first alone cannot not nothing inside against because own yes should must may might can could would will quick green zero work public main present achieved applicable""".split())
VERBS = set("""need want offer ship start end stop read write name print carry disclose record state include report hold return keep add measure run check test cover provide emit list support accept expose use give reach populate select compute place store mark treat create set define produce take perform leave remain stay stand exist come arrive land publish appear follow show mean call answer gain resolve refuse reject describe identify compare sort order group count sum calculate derive convert transform validate verify assert enforce detect observe collect sample fetch query send receive parse render format flush clear reset update change move delete remove insert append prepend merge split join build compile install execute invoke require allow forbid permit explain distinguish attach register behave suggest ask succeed surface separate iterate""".split())
QUALIFIERS |= set("achieve applicable present")  # qualifiers that add no domain fact
LIT = re.compile(r"`([^`]+)`|\u201c([^\u201d]+)\u201d|\"([^\"]+)\"")
NUM = re.compile(r"(?<![\w.])\d+(?:\.\d+)*(?![\w])")
CITATION_PAREN = re.compile(
    r"\([^()]*(?:\bthe requirement\b|\bClarifications?\b|\bConstraints?\b|\banswers?\b|"
    r"\b(?:D|R|Q|PC|ICR|FR|SC|E|B|K|P|F)-\d+\b|\bQ\d+\b)[^()]*\)")
DECISION_TAG = re.compile(r"\b(?:D|R|Q|PC|ICR|FR|SC|E|B|K|P|F)-\d+(?:\.\d+)*\b|\bQ\d+\b")


def strip_citations(text: str) -> str:
    return DECISION_TAG.sub(" ", CITATION_PAREN.sub(" ", text))
OPT = re.compile(r"(?<![A-Za-z0-9_-])--[A-Za-z0-9-]+")
FILE = re.compile(r"\b[\w./-]+/[\w./-]+\b|\b\w+\.(?:cpp|hpp|h|c|py|sh|cmake|yaml|yml|md|json|txt|puml)\b")
SYNONYM = {
    "requirement": ("record", "entry", "requirement"),
    "record": ("requirement", "entry", "record"),
    "provider": ("provider", "library", "object"),
    "reader": ("provider", "reader"),
    "writer": ("provider", "writer"),
    "execution": ("run", "execution"),
    "host": ("machine", "host"),
    "document": ("page", "document", "record"),
    "plan": ("schedule", "plan", "run"),
    "option": ("flag", "setting", "option"),
    "form": ("shape", "form"),
    "object": ("machine", "entity", "object"),
    "column": ("field", "column"),
    "event": ("sample", "event"),
    "console": ("report", "console"),
    "refusal": ("reject", "refusal", "error"),
    "process": ("run", "process"),
    "suite": ("suite", "suit"),
    "lane": ("branch", "change", "step", "lane"),
    "collection": ("catalog", "registry", "collection"),
    "threshold": ("limit", "cap", "threshold"),
    "figure": ("value", "number", "reading", "figure"),
    "status": ("state", "status"),
    "function": ("accessor", "api", "call", "function"),
    "word": ("term", "token", "word"),
    "step": ("stage", "phase", "step"),
    "level": ("tier", "degree", "level"),
    "catalog": ("registry", "catalog"),
    "text": ("prose", "string", "text"),
    "loop": ("iteration", "loop"),
    "output": ("reading", "value", "report", "output"),
    "error": ("failure", "diagnostic", "error"),
    "api": ("function", "accessor", "interface", "api"),
    "register": ("registration", "register"),
    "attach": ("bind", "connect", "attach"),
    "verdict": ("result", "state", "verdict"),
    "vocabulary": ("term", "word", "name", "vocabulary"),
    "statement": ("declaration", "line", "statement"),
    "diagnostic": ("error", "message", "diagnostic"),
    "suggest": ("name", "report", "suggest"),
    "behave": ("treat", "act", "operate", "behave"),
    "path": ("path", "route"),
    "line": ("line", "row"),
    "rule": ("policy", "rule", "requirement"),
    "target": ("goal", "target"),
    "command": ("invocation", "command"),
    "method": ("method", "way"),
    "key": ("key", "field"),
}


def norm(text: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9 ]+", " ", str(text).lower()).split())


def stem(word: str) -> str:
    word = word.lower()
    for _ in range(3):
        before = word
        if word.endswith(("ies", "ied")) and len(word) - 3 >= 3:
            word = word[:-3] + "y"
        elif word.endswith("ing") and len(word) - 3 >= 3:
            word = word[:-3]
        elif word.endswith("ed") and len(word) - 2 >= 3 and not word.endswith("eed"):
            word = word[:-2]
        elif word.endswith("es") and len(word) - 2 >= 3:
            word = word[:-2]
        elif word.endswith("s") and not word.endswith("ss") and len(word) - 1 >= 3:
            word = word[:-1]
        elif word.endswith("e") and len(word) > 3:
            word = word[:-1]
        if word == before:
            break
    return word


VERB_STEMS = {stem(word) for word in VERBS}
ACTOR_STEMS = {stem(word) for word in ACTORS}
QUALIFIER_STEMS = {stem(word) for word in QUALIFIERS}
FUNCTION_STEMS = {stem(word) for word in FUNCTION_WORDS}
SYNONYM_BY_STEM = {stem(word): values for word, values in SYNONYM.items()}


def literals(text: str) -> list[str]:
    return [norm(a or b or d) for a, b, d in LIT.findall(text)]


def strip_atoms(text: str) -> str:
    body = LIT.sub(" ", text)
    body = OPT.sub(" ", body)
    body = NUM.sub(" ", body)
    body = FILE.sub(" ", body)
    return body


def display_word(stem_value: str, *texts: str) -> str | None:
    for text in texts:
        for word in norm(strip_atoms(text or "")).split():
            if stem(word) == stem_value:
                return word
    return None


def alias_index(aliases: dict | None) -> dict[str, str]:
    if not isinstance(aliases, dict):
        return {}
    out: dict[str, str] = {}
    for key, value in aliases.items():
        key_stem = stem(norm(str(key)))
        norm_value = norm(str(value))
        if key_stem in out and out[key_stem] != norm_value:
            raise ValueError(f"duplicate alias stem {key_stem}")
        out[key_stem] = norm_value
    return out


def key_nouns(text: str) -> list[str]:
    out = []
    for word in norm(strip_atoms(text)).split():
        if len(word) <= 2:
            continue
        token = stem(word)
        if word in FUNCTION_WORDS or token in FUNCTION_STEMS:
            continue
        if token in ACTOR_STEMS or token in QUALIFIER_STEMS or token in VERB_STEMS:
            continue
        out.append(token)
    return out


def atoms(text: str) -> dict:
    body = norm(strip_atoms(text))
    return {
        "literals": literals(text),
        "numbers": NUM.findall(strip_citations(text)),
        "options": [value.lower() for value in OPT.findall(text)],
        "files": [norm(value) for value in FILE.findall(text)],
        "nouns": sorted(set(key_nouns(body))),
    }


def raw_target(rec: dict) -> str:
    statement = str(rec.get("statement", ""))
    criteria = str((rec.get("verification") or {}).get("criteria", ""))
    return norm(strip_citations(statement)) + " " + norm(strip_citations(criteria))


def statement_target(rec: dict) -> str:
    return norm(rec.get("statement", ""))


def hard_atoms_present(need: dict, raw: str, rec: dict) -> bool:
    if not all(value in raw for value in need["literals"]):
        return False
    for value in need["numbers"]:
        if not re.search(r"(?<![\w.])" + re.escape(value) + r"(?![\w.])", raw):
            return False
    if not all(value in raw for value in need["options"]):
        return False
    return all(value in raw for value in need["files"])


LIST_VERBS = ("disclose", "print", "name", "carry", "list", "hold", "return",
              "include", "report", "state", "record", "expose", "provide", "emit")
LIST_CLAUSE = re.compile(
    r"(?i)^(.*?\bshall\s+(?:" + "|".join(LIST_VERBS) + r")\s+)(.+)$")


def _split_top_level_commas(text: str) -> list[str]:
    parts: list[str] = []
    buf: list[str] = []
    depth = 0
    quote = ""
    for char in text:
        if quote:
            buf.append(char)
            if char == quote:
                quote = ""
        elif char in "`\"'":
            quote = char
            buf.append(char)
        elif char in "([{":
            depth += 1
            buf.append(char)
        elif char in ")]}":
            depth = max(0, depth - 1)
            buf.append(char)
        elif char == "," and depth == 0:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(char)
    parts.append("".join(buf))
    return parts


FRAGMENT_GUARD = frozenset({
    "The result shall record the report",
    "`--help` shall print and",
    "The main-page section `The command line` shall carry and",
    "The tree shall state and",
    "When a node's row carries threshold text, the block shall print and",
    "That row, and every other blocked row the harness execution writes, shall carry and",
    "With no `--jitter-probe` option, there shall carry the by-hand master-worktree diff "
    "of quickstart.md records the manual check (D-1)",
    "A grouped run's console line for one context shall name and",
    "The record shall name the exit status it ended with",
    "Every record of `EntryHunt::entries` of a hunter run shall carry since that list "
    "covers every planned column of the run",
})


def split_items(clause: str) -> list[str]:
    """Split a verb phrase into one unit for each list item."""
    parts = re.split(r",\s+", clause)
    items = [parts[0]]
    for part in parts[1:]:
        body = re.sub(r"(?i)^(?:and|or)\s+", "", part.strip())
        first = (body.split()[0].lower().strip(",;:.()") if body.split() else "")
        if first in VERBS or first in {"no", "not"} or stem(first) in VERB_STEMS:
            items.append(body)
        else:
            items[-1] = items[-1] + ", " + part.strip()
    if len(items) == 1:
        match = LIST_CLAUSE.match(clause)
        if match and "," in match.group(2):
            prefix = match.group(1)
            raw = match.group(2).strip()
            list_parts = []
            for index, part in enumerate(_split_top_level_commas(raw)):
                part = part.strip()
                if index:
                    part = re.sub(r"(?i)^(?:and|or)\s+", "", part)
                if part:
                    list_parts.append(part)
            stop = re.compile(
                r"(?i)^(?:so|because|while|where|when|which|that|until|unless|if|"
                r"then|but|though|although|as|with|without|for|from|to|in|on|at|"
                r"by|per|through|into|over|under|between|within|beside|against)\b")
            if len(list_parts) > 1 and not stop.match(list_parts[1]):
                candidates = [prefix + part.rstrip(".,;") for part in list_parts]
                if not any(item in FRAGMENT_GUARD for item in candidates):
                    return candidates
    return [re.sub(r"(?i)[,;]?\s+(?:and|or)\s*$", "", item).strip().rstrip(",;") or item
            for item in items]


def split_clauses(statement: str) -> list[str]:
    """Split a master statement into one clause per shall and per list item."""
    out = []
    text = re.sub(r"\s+", " ", str(statement)).strip()
    for sentence in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9(`\"])", text):
        if "shall" not in sentence.lower():
            continue
        for segment in re.split(r";\s+", sentence):
            parts = re.split(r"(?i)\s+shall\s+", segment)
            if len(parts) < 2:
                continue
            subject = parts[0].strip()
            for verb in parts[1:]:
                clause = f"{subject} shall {verb.strip()}"
                for item in split_items(clause):
                    item = item.strip().rstrip(",;")
                    if item:
                        out.append(item)
    return out


def master_units() -> list[dict]:
    import yaml
    data = yaml.safe_load(MASTER.read_text(encoding="utf-8"))
    rows = data.get("records") if isinstance(data, dict) else data
    out = []
    for rec in rows or []:
        statement = str(rec.get("statement", "") or "").strip()
        if not statement:
            continue
        clauses = split_clauses(statement) or [statement]
        for index, clause in enumerate(clauses):
            out.append({"master_id": rec["id"], "unit": index, "text": clause.strip(),
                        "area": rec.get("area", ""), "component": rec.get("component", "")})
    return out


def store(root: Path | None = None) -> dict:
    import yaml
    out = {}
    for path in sorted(((root or ROOT) / "datamodel" / "requirements").rglob("*.yaml")):
        try:
            data = yaml.safe_load(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        if not isinstance(data, dict) or "metadata" not in data:
            continue
        for rec in data.get("requirements") or []:
            if isinstance(rec, dict) and rec.get("id"):
                out[str(rec["id"])] = rec
    if PROCESS.is_file():
        pdata = yaml.safe_load(PROCESS.read_text(encoding="utf-8")) or {}
        for rec in pdata.get("requirements") or []:
            if isinstance(rec, dict) and rec.get("id"):
                out.setdefault(str(rec["id"]), rec)
    return out


_LANE_MODULE = None


def lane_module():
    global _LANE_MODULE
    if _LANE_MODULE is None:
        path = ROOT / "test" / "rdct_store_gate.py"
        spec = importlib.util.spec_from_file_location("rdct_store_gate_rules", path)
        _LANE_MODULE = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(_LANE_MODULE)
    return _LANE_MODULE


def lane_issue(row: dict) -> str:
    return lane_module().process_row_issue(row)


def superseded_entries() -> dict[tuple[str, int], dict]:
    import yaml
    if not SUPERSEDED.is_file():
        return {}
    data = yaml.safe_load(SUPERSEDED.read_text(encoding="utf-8"))
    if not isinstance(data, list):
        return {}
    return {(str(row.get("master_id")), int(row.get("unit", 0))): row
            for row in data if isinstance(row, dict)}


def note_for(need: dict, clause: str, rec: dict, aliases: dict[str, str]) -> str:
    left = " ".join(clause.split()[:10])
    right = " ".join(str(rec.get("statement", "")).split()[:14])
    pieces = [f'Clause "{left}" is stated by "{right}".']
    statement = str(rec.get("statement", ""))
    criteria = str((rec.get("verification") or {}).get("criteria", ""))
    index = alias_index(aliases)
    carried = [noun for noun in sorted(need["nouns"]) if noun not in index]
    if carried:
        shown = [display_word(noun, clause, statement, criteria) or noun for noun in carried]
        pieces.append(f'The clause nouns {", ".join(shown[:4])} are carried by the target.')
    for noun, word in sorted(index.items()):
        shown_noun = display_word(noun, clause, statement, criteria) or noun
        pieces.append(f'The clause noun {shown_noun} maps to the target word {word}.')
    return " ".join(pieces)


def prepare(rows: dict) -> dict:
    out = {}
    for rid, rec in rows.items():
        raw = raw_target(rec)
        out[rid] = (rec, raw, set(key_nouns(raw)))
    return out


def pick_target(need: dict, unit: dict, prepared: dict):
    """Pick the record with the fewest missing clause nouns; registry rows come first."""
    best = None
    for lane_pass in (0, 1):
        for rid, (rec, raw, tokens) in prepared.items():
            if ("lane_step" in rec) != bool(lane_pass):
                continue
            if lane_pass and lane_issue(rec):
                continue
            if not hard_atoms_present(need, raw, rec):
                continue
            missing = [noun for noun in need["nouns"] if noun not in tokens]
            same = 0 if rid == unit["master_id"] else 1
            key = (len(missing), same, -len(set(need["nouns"]) & tokens))
            if best is None or key < best[0]:
                best = (key, rec, missing)
        if best is not None and not lane_pass:
            break
    return (best[1], best[2]) if best else (None, [])


def alias_for(noun: str, raw: str) -> str:
    for word in SYNONYM_BY_STEM.get(noun, ()):
        token = norm(word)
        if token and token in raw:
            return token
    return ""


def build_ledger() -> list[dict]:
    import yaml
    rows = store()
    prepared = prepare(rows)
    superseded = superseded_entries()
    ledger = []
    for unit in master_units():
        need = atoms(unit["text"])
        key = (unit["master_id"], unit["unit"])
        entry = superseded.get(key)
        if entry is not None:
            ledger.append({"master_id": key[0], "unit": key[1], "text": unit["text"],
                           "requirement": "superseded", "match": "superseded",
                           "note": str(entry.get("reason") or "")})
            continue
        rec, missing = pick_target(need, unit, prepared)
        if rec is None:
            ledger.append({"master_id": key[0], "unit": key[1], "text": unit["text"],
                           "requirement": None, "match": None,
                           "note": "No current record carries every literal, number, option, file, or domain noun."})
            continue
        rid = str(rec["id"])
        raw = raw_target(rec)
        if "lane_step" in rec:
            reason = lane_issue(rec)
            if reason:
                ledger.append({"master_id": key[0], "unit": key[1], "text": unit["text"],
                               "requirement": None, "match": None,
                               "note": f"The mapped process row fails the lane rule {reason}."})
                continue
            ledger.append({"master_id": key[0], "unit": key[1], "text": unit["text"],
                           "requirement": rid, "match": "allowed-process",
                           "note": f'The retained lane step "{rec.get("lane_step")}" carries the clause.'})
            continue
        statement_raw = norm(rec.get("statement", ""))
        if norm(unit["text"]) and norm(unit["text"]) in statement_raw:
            ledger.append({"master_id": key[0], "unit": key[1], "text": unit["text"],
                           "requirement": rid, "match": "exact",
                           "note": f'The statement of {rid} carries the clause text.'})
            continue
        aliases = {}
        unresolved = []
        for noun in missing:
            word = alias_for(noun, raw)
            if word:
                aliases[noun] = word
            else:
                unresolved.append(noun)
        if unresolved:
            ledger.append({"master_id": key[0], "unit": key[1], "text": unit["text"],
                           "requirement": None, "match": None,
                           "note": f'{rid} lacks the clause nouns {", ".join(unresolved)}.'})
            continue
        if not missing:
            ledger.append({"master_id": key[0], "unit": key[1], "text": unit["text"],
                           "requirement": rid, "match": "semantic",
                           "note": f'The statement or criteria of {rid} carries every clause noun.'})
        else:
            ledger.append({"master_id": key[0], "unit": key[1], "text": unit["text"],
                           "requirement": rid, "match": "manual",
                           "aliases": aliases,
                           "note": note_for(need, unit["text"], rec, aliases)})
    if DECISIONS.is_file():
        decided = yaml.safe_load(DECISIONS.read_text(encoding="utf-8")) or []
        by_key = {(str(row.get("master_id")), int(row.get("unit", 0))): row
                  for row in decided if isinstance(row, dict)}
        for index, row in enumerate(ledger):
            chosen = by_key.get((row["master_id"], row["unit"]))
            if chosen and str(chosen.get("text", row["text"])) == row["text"]:
                ledger[index] = {key: chosen[key] for key in
                                 ("master_id", "unit", "text", "requirement", "match", "note", "aliases")
                                 if key in chosen}
    LEDGER.write_text(yaml.dump(ledger, sort_keys=False, width=100, allow_unicode=True), encoding="utf-8")
    return ledger


def hard_atom_issues(key, need: dict, raw: str, target: dict, aliases: dict) -> list[str]:
    out = []
    target_text = strip_citations(str(target.get("statement") or ""))
    criteria = strip_citations(str((target.get("verification") or {}).get("criteria") or ""))
    target_raw = norm(raw)
    target_options = set(atoms(target_text + " " + criteria)["options"])
    alias_words = set(alias_index(aliases).values())
    for field, label in (("literals", "literal"), ("numbers", "number"),
                         ("options", "option"), ("files", "file")):
        for value in dict.fromkeys(need[field]):
            norm_value = norm(value)
            if field == "options":
                present = value in target_options
            elif field == "numbers":
                present = re.search(
                    r"(?<![\w])" + re.escape(norm_value) + r"(?![\w])",
                    target_raw) is not None
            else:
                present = norm_value in target_raw
            if present or norm_value in alias_words:
                continue
            out.append(
                f"OBLIG-HARD-ATOM {key}: the clause {label} {value} "
                "is not in the target statement or an alias")
    return out


TEMPLATE_NOTE = re.compile(
    r"^(?:the\s+)?(?:source\s+|master\s+)?clause\s+maps\s+to\b"
    r"|\b(?:observes|records|states|shows)\s+(?:the\s+)?"
    r"(?:same|equivalent|identical|matching)\s+(?:behavior|behaviour|result|outcome)\b",
    re.I)

# The superseded rows the migration machine wrote carry a fixed fingerprint:
# a prefix and two sentences. A row that stands one of them hides the ruling
# behind the template instead of naming its own master, commit, or case.
TEMPLATE_PREFIX = re.compile(r"^\s*(?:Continuation fragment|Template)\b", re.I)
TEMPLATE_SENTENCES = (
    "is the controlling disposition for this migrated clause set",
    "belongs to the same master statement and unit 0 disposition",
)


def note_issues(key, row: dict, rows: dict) -> list[str]:
    out = []
    note = str(row.get("note") or row.get("reason") or "")
    low = note.lower()
    flat = " ".join(low.split())
    if len(note.split()) < 12:
        out.append(f"OBLIG-MANUAL {key}: the manual note holds fewer than 12 words")
    if TEMPLATE_NOTE.search(flat):
        out.append(f"OBLIG-MANUAL {key}: the manual note is the template")
    need = atoms(str(row.get("text", "")))
    raw = ""
    target = rows.get(str(row.get("requirement")))
    if target is not None:
        raw = raw_target(target)
    if not any(noun in set(key_nouns(note)) for noun in need["nouns"]):
        out.append(f"OBLIG-MANUAL {key}: the manual note names no clause noun")
    quotes = [norm(value) for value in re.findall(r"\"([^\"]{8,})\"", note)]
    clause_text = norm(row.get("text", ""))
    clause_quote = any(len(value.split()) >= 3 and value in clause_text for value in quotes)
    target_quote = any(len(value.split()) >= 3 and value in raw for value in quotes)
    if not clause_quote:
        out.append(f"OBLIG-MANUAL {key}: the note quotes no clause words")
    if not target_quote:
        out.append(f"OBLIG-MANUAL {key}: the note quotes no target words")
    aliases = row.get("aliases") or {}
    if not isinstance(aliases, dict):
        out.append(f"OBLIG-MANUAL {key}: aliases must map a clause noun to a target word")
        index = {}
    else:
        index = alias_index(aliases)
    target_tokens = set(key_nouns(raw))
    for noun in need["nouns"]:
        if noun in target_tokens:
            continue
        word = index.get(noun, "")
        if not word or word not in raw:
            out.append(f"OBLIG-MANUAL {key}: the clause noun {noun} is not in the target or an alias")
    for noun in index:
        if noun not in need["nouns"]:
            out.append(f"OBLIG-MANUAL {key}: the alias {noun} is not a clause noun")
    if target is not None:
        out.extend(hard_atom_issues(key, need, raw_target(target), target, index))
        if not (target.get("verification") or {}).get("deciding"):
            out.append(f"OBLIG-MANUAL {key}: the mapped requirement has no deciding case")
    return out


def superseded_key(text: str) -> str:
    value = re.sub(r"\b(?:SG|FR|SC|D|R|Q|PC|ICR|E|B|K|P|F)-[A-Za-z0-9.-]+\b", " ", text)
    value = re.sub(r"\b[0-9a-f]{7,40}\b", " ", value, flags=re.I)
    value = re.sub(r"\b[A-Za-z0-9_]+(?:::[A-Za-z0-9_.-]+)+\b", " ", value)
    value = re.sub(r"\b\d+(?:\.\d+)*\b", " ", value)
    return norm(value)


def superseded_issues(entries: dict[tuple[str, int], dict]) -> list[str]:
    out = []
    reasons: dict[str, tuple[str, int]] = {}
    rulings: dict[str, tuple[str, int]] = {}
    for key, row in sorted(entries.items()):
        reason = str(row.get("reason") or "").strip()
        ruling = str(row.get("ruling") or "").strip()
        if not reason:
            out.append(f"OBLIG-SUPERSEDED {key}: no reason stands")
        else:
            reason_key = superseded_key(reason)
            if reason_key in reasons:
                out.append(f"OBLIG-SUPERSEDED {key}: reason repeats {reasons[reason_key]}")
            else:
                reasons[reason_key] = key
        if not ruling:
            out.append(f"OBLIG-SUPERSEDED {key}: no ruling stands")
        else:
            ruling_key = superseded_key(ruling)
            if ruling_key in rulings:
                out.append(f"OBLIG-SUPERSEDED {key}: ruling repeats {rulings[ruling_key]}")
            else:
                rulings[ruling_key] = key
        for field, value in (("reason", reason), ("ruling", ruling)):
            if not value:
                continue
            if TEMPLATE_PREFIX.match(value):
                out.append(f"OBLIG-SUPERSEDED {key}: the {field} is the template prefix")
            flat = " ".join(value.lower().split())
            for sentence in TEMPLATE_SENTENCES:
                if sentence in flat:
                    out.append(f"OBLIG-SUPERSEDED {key}: the {field} carries the template sentence")
    return out


def superseded_sentences(value: str):
    for sent in re.split(r"(?<=[;.]) ", value):
        norm = " ".join(sent.lower().split()).strip()
        if len(norm.split()) >= 4:
            yield norm


def superseded_repeat_sentence_issues(entries: dict[tuple[str, int], dict]) -> list[str]:
    """Flag every sentence that two or more distinct rows repeat.

    The migration machine wrote template sentences into row fields; a row
    that stands one hides its own ruling behind boilerplate. The scope is
    the whole file: any sentence shared by two rows is a finding per row.
    """
    places: dict[str, list[tuple[tuple[str, int], str]]] = {}
    for key, row in sorted(entries.items()):
        for field in ("reason", "ruling"):
            for norm in superseded_sentences(str(row.get(field) or "")):
                places.setdefault(norm, []).append((key, field))
    out = []
    for norm in sorted(places):
        hits = places[norm]
        rows = {key for key, _ in hits}
        if len(rows) < 2:
            continue
        for key, field in hits:
            partners = sorted(row for row in rows if row != key)
            shown = ", ".join(f"{master} unit {unit}" for master, unit in partners[:3])
            more = f", and {len(partners) - 3} more" if len(partners) > 3 else ""
            cut = norm[:60] + "..." if len(norm) > 60 else norm
            out.append(
                f"OBLIG-SUPERSEDED {key}: the {field} sentence '{cut}' repeats with {shown}{more}")
    return out


def errors(root: Path) -> list[str]:
    import yaml
    rows = store(root)
    ledger_rows = yaml.safe_load(LEDGER.read_text(encoding="utf-8")) if LEDGER.is_file() else []
    if not isinstance(ledger_rows, list):
        return ["OBLIG-LEDGER: the ledger is not a list"]
    expected = {(unit["master_id"], unit["unit"]) for unit in master_units()}
    superseded = superseded_entries()
    seen = set()
    out = superseded_issues(superseded)
    out.extend(superseded_repeat_sentence_issues(superseded))
    for row in ledger_rows:
        key = (row.get("master_id"), row.get("unit"))
        seen.add(key)
        req = row.get("requirement")
        if not req:
            out.append(f"OBLIG-DROP {key}: {row.get('note') or 'no current requirement states the master sentence'}")
            continue
        if row.get("match") not in MATCHES:
            out.append(f"OBLIG-MATCH {key}: match {row.get('match')!r} is not one of {sorted(MATCHES)}")
        if row.get("match") == "manual":
            out.extend(note_issues(key, row, rows))
        if row.get("match") == "semantic":
            target = rows.get(str(req))
            if target is not None:
                statement = norm(str(target.get("statement") or ""))
                criteria = str((target.get("verification") or {}).get("criteria") or "")
                statement_tokens = set(key_nouns(statement))
                aliases = row.get("aliases") or {}
                alias_map = alias_index(aliases) if isinstance(aliases, dict) else {}
                for noun in atoms(str(row.get("text", "")))["nouns"]:
                    alias_word = alias_map.get(noun, "")
                    if (
                        noun in statement_tokens
                        or alias_word in statement_tokens
                        or stem(alias_word) in statement_tokens
                    ):
                        continue
                    out.append(
                        f"OBLIG-SEMANTIC-NOUN {key}: the clause noun {noun} "
                        "is not in the target statement")
                master_negated = bool(re.search(
                    r"\b(?:no|not|neither|without|never|none)\b",
                    str(row.get("text", "")), re.I))
                for noun in atoms(str(row.get("text", "")))["nouns"]:
                    if noun in statement:
                        continue
                    hit = [sentence for sentence in re.split(r"(?<=[.])\s+", criteria)
                           if noun in norm(sentence)]
                    if hit and all(
                            bool(re.search(
                                r"\b(?:no|not|neither|without|never|none)\b",
                                sentence, re.I)) != master_negated
                            for sentence in hit):
                        out.append(
                            f"OBLIG-SEMANTIC-POLARITY {key}: the clause noun {noun} "
                            "appears only in a criterion sentence of opposite polarity")
                need = atoms(str(row.get("text", "")))
                aliases = row.get("aliases") or {}
                if isinstance(aliases, dict):
                    out.extend(hard_atom_issues(key, need, raw_target(target), target, aliases))
        if row.get("match") == "superseded":
            entry = superseded.get(key)
            if entry is None:
                out.append(f"OBLIG-SUPERSEDED {key}: superseded.md holds no row for this master text")
            elif norm(row.get("text", "")) != norm(entry.get("text", "")):
                out.append(f"OBLIG-SUPERSEDED {key}: superseded.md holds a different master text")
        if row.get("match") == "allowed-process":
            target = rows.get(str(req))
            if target is None or "lane_step" not in target:
                out.append(f"OBLIG-PROCESS {key}: {req} is not a process row")
            else:
                reason = lane_issue(target)
                if reason:
                    out.append(f"OBLIG-PROCESS {key}: {req} fails the lane rule {reason}")
        elif req != "superseded" and req not in rows:
            out.append(f"OBLIG-UNKNOWN {key}: requirement {req} is not in the store")
        if not row.get("note") and not row.get("reason"):
            out.append(f"OBLIG-REASON {key}: no note stands")
    for key in sorted(expected - seen):
        out.append(f"OBLIG-MISSING {key}: the ledger holds no row")
    for key in sorted(seen - expected):
        out.append(f"OBLIG-EXTRA {key}: the ledger names no master sentence")
    marked = {(str(row.get("master_id")), int(row.get("unit", 0)))
              for row in ledger_rows if isinstance(row, dict) and row.get("match") == "superseded"}
    for key in sorted(set(superseded) - marked):
        out.append(f"OBLIG-SUPERSEDED {key}: no ledger row marks this master text superseded")
    return out


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--data-root", default=None)
    parser.add_argument("--write-ledger", action="store_true")
    args = parser.parse_args(argv)
    if args.write_ledger:
        rows = build_ledger()
        print(f"{len(rows)} rows, {sum(1 for row in rows if not row['requirement'])} with no requirement")
    found = errors(ROOT)
    for line in found:
        print(line)
    print(f"{len(found)} findings")
    return 0 if not found else 1


if __name__ == "__main__":
    raise SystemExit(main())
