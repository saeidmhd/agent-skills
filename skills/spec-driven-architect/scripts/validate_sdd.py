#!/usr/bin/env python3
import sys
import os
import re

FEATURE_REQUIRED = [
    "spec.md",
    "security-test.md",
    "plan.md",
]

def resolve_shared_file(target_dir: str, filename: str):
    # Look for shared root files in target_dir first, then walk up to docs/sdd/
    direct = os.path.join(target_dir, filename)
    if os.path.isfile(direct):
        return direct
    parent = os.path.abspath(os.path.join(target_dir, "..", ".."))
    candidate = os.path.join(parent, filename)
    if os.path.isfile(candidate):
        return candidate
    return None

def validate(sdd_dir: str) -> int:
    if not os.path.isdir(sdd_dir):
        print(f"ERROR: Directory '{sdd_dir}' does not exist.")
        return 1

    norm_path = os.path.normpath(sdd_dir)
    is_feature_dir = os.path.basename(os.path.dirname(norm_path)) == "features"

    errors = []
    for fname in FEATURE_REQUIRED:
        if not os.path.isfile(os.path.join(sdd_dir, fname)):
            errors.append(f"Missing required blueprint file: {fname}")

    const_path = resolve_shared_file(sdd_dir, "constitution.md")
    if not const_path:
        errors.append("Missing required blueprint file: constitution.md (in target or parent docs/sdd/)")

    agents_path = resolve_shared_file(sdd_dir, "AGENTS.md")
    if not agents_path:
        errors.append("Missing required blueprint file: AGENTS.md (in target or parent docs/sdd/)")

    # Detect Agentic/AI scope from constitution.md or spec.md
    is_agentic = False
    ai_keywords = ["agent", "llm", "mcp", "rag", "agentic", "ai"]
    for check_path in [const_path, os.path.join(sdd_dir, "spec.md")]:
        if check_path and os.path.isfile(check_path):
            with open(check_path, "r", encoding="utf-8") as f:
                text = f.read().lower()
            if any(re.search(rf"\b{k}\b", text) for k in ai_keywords):
                is_agentic = True

    if is_agentic:
        agent_arch_path = os.path.join(sdd_dir, "agent-arch.md")
        if not os.path.isfile(agent_arch_path):
            errors.append("Scope includes AI/Agentic components, but 'agent-arch.md' is missing.")
        else:
            with open(agent_arch_path, "r", encoding="utf-8") as f:
                agent_text = f.read()
            for section in ["Topology", "Tools", "Memory", "Guardrails", "Evaluation"]:
                if section.lower() not in agent_text.lower():
                    errors.append(f"agent-arch.md is missing required section: {section}")

    spec_path = os.path.join(sdd_dir, "spec.md")
    if os.path.isfile(spec_path):
        with open(spec_path, "r", encoding="utf-8") as f:
            spec_text = f.read()
        if "TODO" in spec_text or "TBD" in spec_text:
            errors.append("spec.md contains unresolved TODO/TBD placeholders.")
        if not re.search(r"\*\*Given\*\*.*\*\*When\*\*.*\*\*Then\*\*", spec_text, re.DOTALL):
            errors.append("spec.md is missing Given/When/Then Acceptance Criteria.")

    sec_path = os.path.join(sdd_dir, "security-test.md")
    if os.path.isfile(sec_path):
        with open(sec_path, "r", encoding="utf-8") as f:
            sec_text = f.read()
        for req_sec in ["Threat Model", "Abuse Cases", "Testing Pyramid"]:
            if req_sec.lower() not in sec_text.lower():
                errors.append(f"security-test.md is missing required section: {req_sec}")
        if is_agentic and "injection" not in sec_text.lower():
            errors.append("Agentic scope must address prompt injection in security-test.md.")

    if agents_path and os.path.isfile(agents_path):
        with open(agents_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        if len(lines) > 120:
            errors.append(f"AGENTS.md is too long ({len(lines)} lines). Keep under 120 lines.")

    if errors:
        print("SDD VALIDATION FAILED:")
        for err in errors:
            print(f" - {err}")
        return 1

    scope_label = "Brownfield Feature" if is_feature_dir else "Baseline/Greenfield"
    mode = "Hybrid Software + Agentic" if is_agentic else "Software Architecture"
    print(f"SDD VALIDATION PASSED ({scope_label} | {mode} + Security & Test Verified): All blueprints are complete.")
    return 0

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "docs/sdd"
    sys.exit(validate(target))
