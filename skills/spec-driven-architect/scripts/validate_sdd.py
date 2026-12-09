#!/usr/bin/env python3
import sys
import os
import re

BASE_REQUIRED = [
    "constitution.md",
    "spec.md",
    "security-test.md",
    "plan.md",
    "AGENTS.md",
]

def validate(sdd_dir: str) -> int:
    if not os.path.isdir(sdd_dir):
        print(f"ERROR: Directory '{sdd_dir}' does not exist.")
        return 1

    errors = []
    for fname in BASE_REQUIRED:
        if not os.path.isfile(os.path.join(sdd_dir, fname)):
            errors.append(f"Missing required blueprint file: {fname}")

    is_agentic = False
    const_path = os.path.join(sdd_dir, "constitution.md")
    if os.path.isfile(const_path):
        with open(const_path, "r", encoding="utf-8") as f:
            const_text = f.read().lower()
        if any(k in const_text for k in ["agent", "llm", "mcp", "rag", "agentic", "ai"]):
            is_agentic = True

    if is_agentic:
        agent_arch_path = os.path.join(sdd_dir, "agent-arch.md")
        if not os.path.isfile(agent_arch_path):
            errors.append("Project includes AI/Agentic scope, but 'agent-arch.md' is missing.")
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
            errors.append("Agentic project must address prompt injection in security-test.md.")

    agents_path = os.path.join(sdd_dir, "AGENTS.md")
    if os.path.isfile(agents_path):
        with open(agents_path, "r", encoding="utf-8") as f:
            lines = f.readlines()
        if len(lines) > 120:
            errors.append(f"AGENTS.md is too long ({len(lines)} lines). Keep under 120 lines.")

    if errors:
        print("SDD VALIDATION FAILED:")
        for err in errors:
            print(f" - {err}")
        return 1

    mode = "Hybrid Software + Agentic" if is_agentic else "Software Architecture"
    print(f"SDD VALIDATION PASSED ({mode} + Security & Test Verified): All blueprints are complete.")
    return 0

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "docs/sdd"
    sys.exit(validate(target))
