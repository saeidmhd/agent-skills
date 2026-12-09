#!/usr/bin/env python3
"""Validate Spec-Driven-Development (SDD) blueprints.

Usage:
    python3 <skill-dir>/scripts/validate_sdd.py [TARGET_DIR]

TARGET_DIR is either `docs/sdd` (baseline / greenfield) or
`docs/sdd/features/<slug>` (brownfield feature). Default: `docs/sdd`.
`<skill-dir>` is the directory that contains the skill's SKILL.md.

Exit code: 0 = passed (warnings allowed), 1 = failed.
"""
import os
import re
import sys

MAX_AGENTS_LINES = 120

FENCE_RE = re.compile(r"(```|~~~).*?\1", re.S)
HEADING_RE = re.compile(r"(?m)^(#{1,6})\s+(.*?)\s*$")
REQ_HEADING_RE = re.compile(r"^(?:N?FR)-\d+\b")
GWT_RE = re.compile(r"\bGiven\b.*?\bWhen\b.*?\bThen\b", re.S)
UNRESOLVED_RE = re.compile(r"\b(TODO|TBD)\b")
# An unfilled template placeholder such as "[Project Name]" or "[Yes / No]".
# Ignores "[ ]", "[x]", "arr[0]", "Type[]", "[text](url)" and "[ref]: ...".
PLACEHOLDER_RE = re.compile(r"(?<![\w\]\)])\[(?=[^\]\n]*[A-Za-z])[^\]\n]{2,}\](?![(:])")
AGENTIC_RE = re.compile(r"\b(agentic|hybrid|ai|llm)\b", re.I)
NEGATED_AI_RE = re.compile(r"\b(no|without|non)[-\s]+(ai|llm|agentic)\b", re.I)


def read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def strip_code(text):
    return FENCE_RE.sub("", text)


def find_placeholders(text):
    return PLACEHOLDER_RE.findall(strip_code(text))


def has_heading(text, keyword):
    return any(keyword.lower() in title.lower() for _, title in HEADING_RE.findall(strip_code(text)))


def find_sdd_root(target):
    """Nearest ancestor (or self) that is `docs/sdd`; otherwise the target itself."""
    cur = os.path.abspath(target)
    while True:
        if os.path.basename(cur) == "sdd" and os.path.basename(os.path.dirname(cur)) == "docs":
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return os.path.abspath(target)
        cur = parent


def first_existing(paths):
    for p in paths:
        if os.path.isfile(p):
            return p
    return None


def requirement_blocks(text):
    """Return [(id, body)] for every `### FR-xx` / `### NFR-xx` section."""
    clean = strip_code(text)
    heads = list(HEADING_RE.finditer(clean))
    blocks = []
    for i, m in enumerate(heads):
        if REQ_HEADING_RE.match(m.group(2)):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(clean)
            blocks.append((m.group(2).split()[0].rstrip(":"), clean[m.end():end]))
    return blocks


def system_type(const_text):
    m = re.search(r"System Type:\**\s*([^|\n]+)", const_text)
    return m.group(1).strip() if m else None


def collect(target):
    """Return (errors, warnings, info) for the blueprint set in `target`."""
    errors, warnings, info = [], [], {}
    if not os.path.isdir(target):
        return [f"Directory '{target}' does not exist."], warnings, info

    target = os.path.abspath(target)
    sdd_root = find_sdd_root(target)
    in_docs_sdd = os.path.basename(sdd_root) == "sdd" and os.path.basename(os.path.dirname(sdd_root)) == "docs"
    repo_root = os.path.dirname(os.path.dirname(sdd_root)) if in_docs_sdd else sdd_root
    is_feature = os.path.basename(os.path.dirname(target)) == "features"
    info["scope"] = "Brownfield Feature" if is_feature else "Baseline/Greenfield"

    # --- required files -----------------------------------------------------
    texts = {}
    for fname in ("spec.md", "security-test.md", "plan.md"):
        path = os.path.join(target, fname)
        if os.path.isfile(path):
            texts[fname] = read(path)
        else:
            errors.append(f"Missing required blueprint file: {fname}")

    const_path = first_existing([os.path.join(target, "constitution.md"),
                                 os.path.join(sdd_root, "constitution.md")])
    if const_path:
        texts["constitution.md"] = read(const_path)
    else:
        errors.append("Missing required blueprint file: constitution.md (in target or docs/sdd/)")

    # AGENTS.md belongs at the repository root so coding agents auto-load it.
    agent_candidates = [os.path.join(repo_root, "AGENTS.md")]
    if not in_docs_sdd:  # standalone folders (e.g. the repo's examples/) keep AGENTS.md beside the blueprints
        agent_candidates.append(os.path.join(target, "AGENTS.md"))
    agents_path = first_existing(agent_candidates)
    if not agents_path and in_docs_sdd:
        legacy = os.path.join(sdd_root, "AGENTS.md")
        if os.path.isfile(legacy):
            agents_path = legacy
            warnings.append("AGENTS.md found only at docs/sdd/AGENTS.md; move it to the repository root "
                            "so coding agents load it automatically.")
    if agents_path:
        texts["AGENTS.md"] = read(agents_path)
        n = len(texts["AGENTS.md"].splitlines())
        if n > MAX_AGENTS_LINES:
            errors.append(f"AGENTS.md is too long ({n} lines). Keep under {MAX_AGENTS_LINES} lines.")
    else:
        errors.append(f"Missing required file: AGENTS.md (expected at repository root: {repo_root})")

    # --- agentic scope (explicit fields, not keyword guessing) ----------------
    const_text = texts.get("constitution.md", "")
    spec_text = texts.get("spec.md", "")
    stype = system_type(const_text) if const_text else None
    if const_text and stype is None:
        errors.append("constitution.md has no 'System Type:' line "
                      "(use 'Pure Software', 'Agentic AI' or 'Hybrid').")
    const_agentic = bool(stype and not stype.startswith("[")
                         and AGENTIC_RE.search(NEGATED_AI_RE.sub("", stype)))
    m = re.search(r"AI\s*/\s*Agentic Scope:\**\s*(\w+)", spec_text)
    spec_agentic = bool(m and m.group(1).lower() == "yes")
    is_agentic = const_agentic or spec_agentic
    info["mode"] = "Hybrid Software + Agentic" if is_agentic else "Software Architecture"

    # --- placeholder / TODO hygiene on every blueprint -------------------------
    for name, text in texts.items():
        if UNRESOLVED_RE.search(strip_code(text)):
            errors.append(f"{name} contains unresolved TODO/TBD markers.")
        ph = find_placeholders(text)
        if ph:
            sample = ", ".join(ph[:3])
            errors.append(f"{name} still contains {len(ph)} unfilled placeholder(s), e.g. {sample}")

    # --- spec.md: every FR/NFR needs its own Given/When/Then --------------------
    if spec_text:
        blocks = requirement_blocks(spec_text)
        if not blocks:
            errors.append("spec.md defines no requirements (expected headings like '### FR-01: ...').")
        for rid, body in blocks:
            if not GWT_RE.search(body):
                errors.append(f"spec.md: {rid} is missing Given/When/Then Acceptance Criteria.")
        # traceability: each requirement must appear in plan.md's TDD matrix
        plan_text = texts.get("plan.md")
        if plan_text:
            for rid, _ in blocks:
                if not re.search(re.escape(rid) + r"\b", plan_text):
                    errors.append(f"plan.md does not reference {rid} (add it to the TDD Verification Matrix).")

    # --- security-test.md ---------------------------------------------------
    sec_text = texts.get("security-test.md")
    if sec_text:
        for sec in ("Threat Model", "Abuse Cases", "Testing Pyramid"):
            if not has_heading(sec_text, sec):
                errors.append(f"security-test.md is missing required section heading: {sec}")
        if is_agentic and "injection" not in sec_text.lower():
            errors.append("Agentic scope must address prompt injection in security-test.md.")

    # --- agent-arch.md (only when AI/agentic) ---------------------------------
    if is_agentic:
        aa = os.path.join(target, "agent-arch.md")
        if not os.path.isfile(aa):
            errors.append("Scope includes AI/Agentic components, but 'agent-arch.md' is missing.")
        else:
            aa_text = read(aa)
            for sec in ("Topology", "Tools", "Memory", "Guardrails", "Evaluation"):
                if not has_heading(aa_text, sec):
                    errors.append(f"agent-arch.md is missing required section heading: {sec}")
            if UNRESOLVED_RE.search(strip_code(aa_text)):
                errors.append("agent-arch.md contains unresolved TODO/TBD markers.")
            ph = find_placeholders(aa_text)
            if ph:
                errors.append(f"agent-arch.md still contains {len(ph)} unfilled placeholder(s), e.g. {ph[0]}")

    # --- soft hint for UI scopes ---------------------------------------------
    g = re.search(r"Graphical UI:\**\s*(\w+)", const_text)
    if g and g.group(1).lower() == "yes" and not os.path.isfile(os.path.join(target, "ui-spec.md")):
        warnings.append("Graphical UI is 'Yes' but there is no ui-spec.md here. If this scope changes the UI, "
                        "run the ui-ux-architect skill before writing frontend code.")
    return errors, warnings, info


def validate(target):
    errors, warnings, info = collect(target)
    for w in warnings:
        print(f"WARNING: {w}")
    if errors:
        print("SDD VALIDATION FAILED:")
        for e in errors:
            print(f" - {e}")
        return 1
    print(f"SDD VALIDATION PASSED ({info['scope']} | {info['mode']}): all blueprints are complete.")
    return 0


if __name__ == "__main__":
    sys.exit(validate(sys.argv[1] if len(sys.argv) > 1 else "docs/sdd"))
