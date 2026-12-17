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
INLINE_CODE_RE = re.compile(r"`([^`\n]*)`")
# Inline code that is entirely a multi-word bracket, e.g. `[install command]`, is still a
# template placeholder; `[Authorize]` or `[FromBody]` is ordinary code.
CODE_PLACEHOLDER_RE = re.compile(r"\[[^\]\n]*\s[^\]\n]*\]")
SYSTEM_TYPES = ("pure software", "agentic ai", "hybrid")
BLOCK_RE = re.compile(r"<!--\s*sdd:start\s*-->(.*?)<!--\s*sdd:end\s*-->", re.S)
STATUS_DRAFT_RE = re.compile(r"(?m)^[>\s*-]*\**Status:\**\s*Draft\b", re.I)
AGENTS_IMPORT_RE = re.compile(r"@(?:\.{1,2}/)?AGENTS\.md\b")


def read(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def strip_code(text):
    return FENCE_RE.sub("", text)


def find_placeholders(text):
    def keep(m):
        return m.group(0) if CODE_PLACEHOLDER_RE.fullmatch(m.group(1).strip()) else ""
    return PLACEHOLDER_RE.findall(INLINE_CODE_RE.sub(keep, strip_code(text)))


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
    """Return [(id, body)] for every `### FR-xx` / `### NFR-xx` section.

    A section ends at the next heading of the same or a higher level, so
    sub-headings such as `#### Acceptance Criteria` stay inside it.
    """
    clean = strip_code(text)
    heads = list(HEADING_RE.finditer(clean))
    blocks = []
    for i, m in enumerate(heads):
        if not REQ_HEADING_RE.match(m.group(2)):
            continue
        end = len(clean)
        for nxt in heads[i + 1:]:
            if len(nxt.group(1)) <= len(m.group(1)) or REQ_HEADING_RE.match(nxt.group(2)):
                end = nxt.start()
                break
        blocks.append((REQ_HEADING_RE.match(m.group(2)).group(0), clean[m.end():end]))
    return blocks


def matrix_ids(plan_text):
    """First column of the TDD Verification Matrix table, or None if there is no matrix."""
    clean = strip_code(plan_text)
    heads = list(HEADING_RE.finditer(clean))
    for i, m in enumerate(heads):
        if "verification matrix" not in m.group(2).lower():
            continue
        end = len(clean)
        for nxt in heads[i + 1:]:
            if len(nxt.group(1)) <= len(m.group(1)):
                end = nxt.start()
                break
        cells = [line.strip().strip("|").split("|")[0]
                 for line in clean[m.end():end].splitlines() if line.strip().startswith("|")]
        return set(re.findall(r"(?<![A-Za-z0-9-])N?FR-\d+(?!\d)", " ".join(cells)))
    return None


def system_type(const_text):
    m = re.search(r"System Type:\**\s*([^|\n]+)", const_text)
    return m.group(1).strip(" *`") if m else None


def check_claude_md(repo_root, agents_path, warnings):
    """Claude Code skips AGENTS.md by default when a CLAUDE.md exists."""
    found = [p for p in (os.path.join(repo_root, "CLAUDE.md"),
                         os.path.join(repo_root, ".claude", "CLAUDE.md")) if os.path.isfile(p)]
    if not found:
        return
    if any(os.path.samefile(p, agents_path) or AGENTS_IMPORT_RE.search(read(p)) for p in found):
        return
    warnings.append("CLAUDE.md exists but does not import AGENTS.md, so Claude Code will not load it by "
                    "default. Add an '@AGENTS.md' line to CLAUDE.md ('@../AGENTS.md' from .claude/).")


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
        full = read(agents_path)
        total = len(full.splitlines())
        block = BLOCK_RE.search(full)
        if block:
            # A user-owned AGENTS.md: only the delimited section is ours to judge.
            texts["AGENTS.md"] = block.group(1)
            n = len(block.group(1).strip().splitlines())
            if n > MAX_AGENTS_LINES:
                errors.append(f"AGENTS.md Spec-Driven section is too long ({n} lines). "
                              f"Keep under {MAX_AGENTS_LINES} lines.")
            elif total > MAX_AGENTS_LINES:
                warnings.append(f"AGENTS.md has {total} lines in total (recommended under {MAX_AGENTS_LINES}).")
        else:
            texts["AGENTS.md"] = full
            if total > MAX_AGENTS_LINES:
                errors.append(f"AGENTS.md is too long ({total} lines). Keep under {MAX_AGENTS_LINES} lines. "
                              "For a pre-existing file, wrap the added section in "
                              "<!-- sdd:start --> / <!-- sdd:end -->.")
        check_claude_md(repo_root, agents_path, warnings)
    else:
        errors.append(f"Missing required file: AGENTS.md (expected at repository root: {repo_root})")

    # --- agentic scope (explicit fields, not keyword guessing) ----------------
    const_text = texts.get("constitution.md", "")
    spec_text = texts.get("spec.md", "")
    stype = system_type(const_text) if const_text else None
    if const_text and stype is None:
        errors.append("constitution.md has no 'System Type:' line "
                      "(use 'Pure Software', 'Agentic AI' or 'Hybrid').")
    normalized = stype.lower() if stype else ""
    if stype and not stype.startswith("[") and not normalized.startswith(SYSTEM_TYPES):
        errors.append(f"constitution.md has an unknown System Type '{stype}' "
                      "(start it with 'Pure Software', 'Agentic AI' or 'Hybrid').")
    const_agentic = normalized.startswith(("agentic ai", "hybrid"))
    m = re.search(r"AI\s*/\s*Agentic Scope:\**\s*([^\n]*)", spec_text)
    scope = m.group(1).strip(" *`").lower() if m else ""
    scope_word = re.match(r"[a-z]*", scope).group(0)
    if spec_text and not scope.startswith("[") and scope_word not in ("yes", "no"):
        errors.append("spec.md needs an 'AI / Agentic Scope:' line set to 'Yes' or 'No'.")
    if is_feature and scope_word == "no":
        is_agentic = False  # a non-AI feature inside an AI project
    else:
        is_agentic = const_agentic or scope_word == "yes"
    info["mode"] = "Hybrid Software + Agentic" if is_agentic else "Software Architecture"

    # --- placeholder / TODO hygiene on every blueprint -------------------------
    for name, text in texts.items():
        if UNRESOLVED_RE.search(strip_code(text)):
            errors.append(f"{name} contains unresolved TODO/TBD markers.")
        ph = find_placeholders(text)
        if ph:
            sample = ", ".join(ph[:3])
            errors.append(f"{name} still contains {len(ph)} unfilled placeholder(s), e.g. {sample}")

    for name, text in texts.items():
        if STATUS_DRAFT_RE.search(text):
            warnings.append(f"{name} is still marked 'Status: Draft' (not approved).")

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
            traced = matrix_ids(plan_text)
            if traced is None:
                errors.append("plan.md is missing required section heading: TDD Verification Matrix")
            else:
                for rid, _ in blocks:
                    if rid not in traced:
                        errors.append(f"plan.md does not reference {rid} in the TDD Verification Matrix.")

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
            if STATUS_DRAFT_RE.search(aa_text):
                warnings.append("agent-arch.md is still marked 'Status: Draft' (not approved).")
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
