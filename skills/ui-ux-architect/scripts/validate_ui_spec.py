#!/usr/bin/env python3
import sys
import os

REQUIRED_SECTIONS = [
    "Design Tokens",
    "Navigation",
    "Screen Specifications",
    "Component Inventory",
    "Accessibility",
]

MANDATORY_STATES = ["Loading", "Empty", "Error", "Offline"]

def validate_ui(filepath: str) -> int:
    if not os.path.isfile(filepath):
        print(f"ERROR: '{filepath}' not found.")
        return 1

    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    errors = []
    if "TODO" in content or "TBD" in content:
        errors.append("ui-spec.md contains unresolved TODO/TBD placeholders.")

    for section in REQUIRED_SECTIONS:
        if section.lower() not in content.lower():
            errors.append(f"Missing required section: {section}")

    for state in MANDATORY_STATES:
        if state.lower() not in content.lower():
            errors.append(f"Missing mandatory UI state definition: {state}")

    if errors:
        print("UI SPEC VALIDATION FAILED:")
        for err in errors:
            print(f" - {err}")
        return 1

    print("UI SPEC VALIDATION PASSED: All design tokens, states, and accessibility rules are defined.")
    return 0

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "docs/sdd/ui-spec.md"
    sys.exit(validate_ui(target))
