#!/usr/bin/env python3
"""Validate a ui-spec.md produced by the ui-ux-architect skill.

Usage:
    python3 <skill-dir>/scripts/validate_ui_spec.py [PATH_TO_ui-spec.md]

`<skill-dir>` is the directory that contains the skill's SKILL.md.
Errors fail the run (exit 1). Warnings (contrast, missing wireframes) do not.
"""
import os
import re
import sys

REQUIRED_SECTIONS = ["Design Tokens", "Navigation", "Screen Specifications",
                     "Component Inventory", "Accessibility"]
MANDATORY_STATES = ["Loading", "Empty", "Error", "Offline"]

FENCE_RE = re.compile(r"(```|~~~).*?\1", re.S)
HEADING_RE = re.compile(r"(?m)^(#{1,6})\s+(.*?)\s*$")
UNRESOLVED_RE = re.compile(r"\b(TODO|TBD)\b")
PLACEHOLDER_RE = re.compile(r"(?<![\w\]\)])\[(?=[^\]\n]*[A-Za-z])[^\]\n]{2,}\](?![(:])")
HEX = r"`?(#(?:[0-9A-Fa-f]{6}|[0-9A-Fa-f]{3})(?![0-9A-Fa-f]))`?"
TOKEN_ROW_RE = re.compile(rf"(?m)^[ \t]*\|\s*`?([a-z][a-z0-9-]*)`?\s*\|\s*{HEX}[^|\n]*\|\s*{HEX}")
STATUS_DRAFT_RE = re.compile(r"(?m)^[>\s*-]*\**Status:\**\s*Draft\b", re.I)
EMPTY_VALUES = {"", "-", "—", "n/a", "na", "none"}


def _luminance(hex_color):
    def chan(c):
        c = c / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)


def contrast(a, b):
    la, lb = _luminance(a), _luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def screen_blocks(raw):
    """Return [(title, body_with_code)] for every 'Screen N' heading."""
    # Mask fenced code so '#' lines inside wireframes are not read as headings,
    # but keep the raw text so we can still detect that a wireframe exists.
    masked = FENCE_RE.sub(lambda m: " " * len(m.group(0)), raw)
    heads = list(HEADING_RE.finditer(masked))
    blocks = []
    for i, m in enumerate(heads):
        if re.match(r"Screen\s+\d+", m.group(2), re.I):
            level = len(m.group(1))
            end = len(raw)
            for nxt in heads[i + 1:]:
                if len(nxt.group(1)) <= level:
                    end = nxt.start()
                    break
            blocks.append((m.group(2), raw[m.end():end]))
    return blocks


def defines_state(body, state):
    """True if `body` has a labelled, non-empty definition of `state`.

    Accepts a list item (`- **Loading:** ...`, optionally with the text on
    indented lines below) or a table row (`| Loading | ... |`).
    """
    lines = body.splitlines()
    item = re.compile(rf"^([ \t]*)[-*+][ \t]+(?:\*\*|__)?{state}(?:\*\*|__)?[ \t]*:(?:\*\*|__)?(.*)$", re.I)
    row = re.compile(rf"^[ \t]*\|\s*(?:\*\*)?{state}(?:\*\*)?\s*\|([^|]*)", re.I)
    for i, line in enumerate(lines):
        m = item.match(line)
        if m:
            value = m.group(2).strip()
            if not value and i + 1 < len(lines):
                nxt = lines[i + 1]
                if len(nxt) - len(nxt.lstrip()) > len(m.group(1)):
                    value = nxt.strip(" \t-*+")
        else:
            m = row.match(line)
            if not m:
                continue
            value = m.group(1).strip()
        if value.lower().rstrip(".") not in EMPTY_VALUES:
            return True
    return False


def check_tokens(raw, warnings):
    rows = {n: (l, d) for n, l, d in TOKEN_ROW_RE.findall(raw)}
    canvas = rows.get("surface-canvas")
    if not canvas:
        warnings.append("Contrast was not checked: no `surface-canvas` row with light and dark hex values.")
        return
    for name, (light, dark) in rows.items():
        if name.startswith(("surface-", "border-")):
            continue
        # status-* colors are routinely used as text, so they get the text threshold.
        need = 4.5 if name.startswith(("text-", "status-")) else 3.0
        for mode, color, bg in (("light", light, canvas[0]), ("dark", dark, canvas[1])):
            ratio = contrast(color, bg)
            if ratio < need:
                warnings.append(f"Token `{name}` ({mode}) has {ratio:.2f}:1 contrast on surface-canvas "
                                f"(needs >= {need}:1).")


def collect(filepath):
    errors, warnings = [], []
    if not os.path.isfile(filepath):
        return [f"'{filepath}' not found."], warnings
    with open(filepath, "r", encoding="utf-8") as f:
        raw = f.read()
    clean = FENCE_RE.sub("", raw)

    if UNRESOLVED_RE.search(clean):
        errors.append("ui-spec.md contains unresolved TODO/TBD markers.")
    ph = PLACEHOLDER_RE.findall(clean)
    if ph:
        errors.append(f"ui-spec.md still contains {len(ph)} unfilled placeholder(s), e.g. {', '.join(ph[:3])}")

    titles = [t.lower() for _, t in HEADING_RE.findall(clean)]
    for sec in REQUIRED_SECTIONS:
        if not any(sec.lower() in t for t in titles):
            errors.append(f"Missing required section heading: {sec}")

    screens = screen_blocks(raw)
    if not screens:
        errors.append("No screens defined (expected headings like '### Screen 1: Name (`/route`)').")
    for title, body in screens:
        body_nocode = FENCE_RE.sub("", body)
        for state in MANDATORY_STATES:
            if not defines_state(body_nocode, state):
                errors.append(f"'{title}' is missing the {state} state (expected '- **{state}:** ...').")
        if not FENCE_RE.search(body):
            warnings.append(f"'{title}' has no ASCII wireframe block.")

    if STATUS_DRAFT_RE.search(clean):
        warnings.append("ui-spec.md is still marked 'Status: Draft' (not approved).")
    check_tokens(raw, warnings)
    return errors, warnings


def validate_ui(filepath):
    errors, warnings = collect(filepath)
    for w in warnings:
        print(f"WARNING: {w}")
    if errors:
        print("UI SPEC VALIDATION FAILED:")
        for e in errors:
            print(f" - {e}")
        return 1
    print("UI SPEC VALIDATION PASSED: tokens, screens, per-screen states and accessibility rules are defined.")
    return 0


if __name__ == "__main__":
    sys.exit(validate_ui(sys.argv[1] if len(sys.argv) > 1 else "docs/sdd/ui-spec.md"))
