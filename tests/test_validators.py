"""Regression tests for the SDD and UI-spec validators.

Run from the repository root:  python3 -m unittest discover -s tests -v
"""
import importlib.util
import os
import re
import shutil
import tempfile
import unittest

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SDD_SKILL = os.path.join(ROOT, "skills", "spec-driven-architect")
UI_SKILL = os.path.join(ROOT, "skills", "ui-ux-architect")
EXAMPLES = os.path.join(ROOT, "examples")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


sdd = load("validate_sdd", os.path.join(SDD_SKILL, "scripts", "validate_sdd.py"))
ui = load("validate_ui_spec", os.path.join(UI_SKILL, "scripts", "validate_ui_spec.py"))


def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def wr(p, s):
    with open(p, "w", encoding="utf-8") as f:
        f.write(s)


class SddCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.sdd_dir = os.path.join(self.tmp, "docs", "sdd")
        os.makedirs(self.sdd_dir)
        for f in ("constitution.md", "spec.md", "security-test.md", "plan.md", "ui-spec.md"):
            shutil.copy(os.path.join(EXAMPLES, f), self.sdd_dir)
        shutil.copy(os.path.join(EXAMPLES, "AGENTS.md"), os.path.join(self.tmp, "AGENTS.md"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def run_sdd(self, target=None):
        return sdd.collect(target or self.sdd_dir)

    def edit(self, name, old, new):
        p = os.path.join(self.sdd_dir, name)
        s = rd(p)
        self.assertIn(old, s)
        wr(p, s.replace(old, new))

    def test_examples_directory_passes(self):
        errors, _, _ = sdd.collect(EXAMPLES)
        self.assertEqual(errors, [])

    def test_valid_project_passes(self):
        errors, warnings, _ = self.run_sdd()
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

    def test_unfilled_templates_fail(self):
        a = os.path.join(SDD_SKILL, "assets")
        shutil.copy(os.path.join(a, "constitution-template.md"), os.path.join(self.sdd_dir, "constitution.md"))
        shutil.copy(os.path.join(a, "spec-template.md"), os.path.join(self.sdd_dir, "spec.md"))
        errors, _, _ = self.run_sdd()
        joined = "\n".join(errors)
        self.assertIn("unfilled placeholder", joined)
        self.assertIn("constitution.md", joined)
        self.assertIn("spec.md", joined)

    def test_negated_ai_does_not_require_agent_arch(self):
        self.edit("constitution.md", "Pure Software (Deterministic Web App)", "Pure Software (no AI features)")
        errors, _, info = self.run_sdd()
        self.assertEqual(errors, [])
        self.assertEqual(info["mode"], "Software Architecture")

    def test_agentic_system_type_requires_agent_arch(self):
        self.edit("constitution.md", "Pure Software (Deterministic Web App)", "Agentic AI")
        errors, _, _ = self.run_sdd()
        self.assertTrue(any("agent-arch.md" in e for e in errors))

    def test_spec_scope_flag_requires_agent_arch(self):
        self.edit("spec.md", "**AI / Agentic Scope:** No", "**AI / Agentic Scope:** Yes")
        errors, _, _ = self.run_sdd()
        self.assertTrue(any("agent-arch.md" in e for e in errors))

    def test_missing_system_type_is_an_error(self):
        self.edit("constitution.md", "System Type:", "Kind:")
        errors, _, _ = self.run_sdd()
        self.assertTrue(any("System Type" in e for e in errors))

    def test_each_requirement_needs_its_own_gwt(self):
        p = os.path.join(self.sdd_dir, "spec.md")
        s = rd(p)
        start = s.index("### FR-03")
        end = s.index("### FR-04")
        block = s[start:end].replace("**Given**", "**Context**")
        wr(p, s[:start] + block + s[end:])
        errors, _, _ = self.run_sdd()
        self.assertTrue(any("FR-03" in e and "Given/When/Then" in e for e in errors))
        self.assertFalse(any("FR-02" in e and "Given/When/Then" in e for e in errors))

    def test_plan_must_reference_every_requirement(self):
        p = os.path.join(self.sdd_dir, "plan.md")
        s = rd(p)
        s = re.sub(r"(?m)^.*NFR-01.*\n", "", s)
        wr(p, s)
        errors, _, _ = self.run_sdd()
        self.assertTrue(any("NFR-01" in e and "plan.md" in e for e in errors))

    def test_todo_and_placeholder_detected(self):
        self.edit("plan.md", "## 1. Directory Structure", "TODO fix\n[Pick a name]\n\n## 1. Directory Structure")
        errors, _, _ = self.run_sdd()
        self.assertTrue(any("TODO/TBD" in e for e in errors))
        self.assertTrue(any("unfilled placeholder" in e for e in errors))

    def test_checkboxes_links_and_code_are_not_placeholders(self):
        text = "- [ ] task\n- [x] done\n[a link](http://x)\n`Note[]` `arr[0]`\n```\n[Wireframe Box]\n```\n"
        self.assertEqual(sdd.find_placeholders(text), [])

    def test_missing_agents_md_fails(self):
        os.remove(os.path.join(self.tmp, "AGENTS.md"))
        errors, _, _ = self.run_sdd()
        self.assertTrue(any("AGENTS.md" in e for e in errors))

    def test_legacy_agents_location_warns(self):
        shutil.move(os.path.join(self.tmp, "AGENTS.md"), os.path.join(self.sdd_dir, "AGENTS.md"))
        errors, warnings, _ = self.run_sdd()
        self.assertEqual(errors, [])
        self.assertTrue(any("repository root" in w for w in warnings))

    def test_agents_md_line_limit(self):
        wr(os.path.join(self.tmp, "AGENTS.md"), "line\n" * 121)
        errors, _, _ = self.run_sdd()
        self.assertTrue(any("too long" in e for e in errors))

    def test_feature_dir_uses_shared_root_files(self):
        feat = os.path.join(self.sdd_dir, "features", "export-csv")
        os.makedirs(feat)
        for f in ("spec.md", "security-test.md", "plan.md"):
            shutil.move(os.path.join(self.sdd_dir, f), feat)
        errors, _, info = self.run_sdd(feat)
        self.assertEqual(errors, [])
        self.assertEqual(info["scope"], "Brownfield Feature")


    def set_system_type(self, value):
        self.edit("constitution.md", "Pure Software (Deterministic Web App)", value)

    def test_nfr_does_not_satisfy_fr_traceability(self):
        p = os.path.join(self.sdd_dir, "plan.md")
        wr(p, re.sub(r"(?<!N)FR-01", "FR-XX", rd(p)))
        errors, _, _ = self.run_sdd()
        self.assertEqual(len(errors), 1)
        self.assertIn("FR-01", errors[0])

    def test_ids_outside_matrix_do_not_count(self):
        p = os.path.join(self.sdd_dir, "plan.md")
        s = rd(p)
        ids = " ".join(f"FR-0{i}" for i in range(1, 9)) + " NFR-01"
        wr(p, s.split("## 3.")[0] + ids + "\n\n## 3. TDD Verification Matrix\n| Requirement ID |\n")
        errors, _, _ = self.run_sdd()
        self.assertEqual(sum("Verification Matrix" in e for e in errors), 9)

    def test_ai_free_is_pure_software(self):
        self.set_system_type("Pure Software (AI-free)")
        self.assertEqual(self.run_sdd()[0], [])

    def test_unknown_system_type_fails(self):
        self.set_system_type("Agent-based")
        self.assertTrue(any("unknown System Type" in e for e in self.run_sdd()[0]))

    def test_invalid_ai_scope_fails(self):
        self.edit("spec.md", "**AI / Agentic Scope:** No", "**AI / Agentic Scope:** Maybe")
        self.assertTrue(any("'Yes' or 'No'" in e for e in self.run_sdd()[0]))

    def test_non_ai_feature_in_hybrid_project(self):
        self.set_system_type("Hybrid")
        feat = os.path.join(self.sdd_dir, "features", "export-csv")
        os.makedirs(feat)
        for f in ("spec.md", "security-test.md", "plan.md"):
            shutil.move(os.path.join(self.sdd_dir, f), feat)
        self.assertEqual(self.run_sdd(feat)[0], [])

    def test_subheading_inside_requirement(self):
        p = os.path.join(self.sdd_dir, "spec.md")
        wr(p, rd(p).replace("- **Acceptance Criteria:**", "#### Acceptance Criteria"))
        self.assertEqual(self.run_sdd()[0], [])

    def test_inline_code_attribute_is_not_placeholder(self):
        self.assertEqual(sdd.find_placeholders("Use `[Authorize]` and `[FromBody]`."), [])
        self.assertEqual(sdd.find_placeholders("Run `[install command]`."), ["[install command]"])

    def test_long_user_agents_md_with_markers(self):
        p = os.path.join(self.tmp, "AGENTS.md")
        wr(p, "TODO: user note\n" * 150 + "<!-- sdd:start -->\n## Spec-Driven Workflow\n- ok\n<!-- sdd:end -->\n")
        errors, warnings, _ = self.run_sdd()
        self.assertEqual(errors, [])
        self.assertTrue(any("in total" in w for w in warnings))

    def test_claude_md_must_import_agents_md(self):
        p = os.path.join(self.tmp, "CLAUDE.md")
        wr(p, "# Rules\n")
        self.assertTrue(any("@AGENTS.md" in w for w in self.run_sdd()[1]))
        wr(p, "# Rules\n@AGENTS.md\n")
        self.assertEqual(self.run_sdd()[1], [])

    def test_draft_blueprint_warns(self):
        p = os.path.join(self.sdd_dir, "plan.md")
        wr(p, rd(p).replace("**Status:** Approved", "**Status:** Draft"))
        self.assertTrue(any("Draft" in w for w in self.run_sdd()[1]))


class UiCase(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.path = os.path.join(self.tmp, "ui-spec.md")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_example_passes_without_warnings(self):
        errors, warnings = ui.collect(os.path.join(EXAMPLES, "ui-spec.md"))
        self.assertEqual((errors, warnings), ([], []))

    def test_unfilled_template_fails(self):
        errors, _ = ui.collect(os.path.join(UI_SKILL, "assets", "ui-spec-template.md"))
        self.assertTrue(any("unfilled placeholder" in e for e in errors))

    def test_state_missing_in_one_screen_fails(self):
        s = rd(os.path.join(EXAMPLES, "ui-spec.md"))
        start = s.index("### Screen 2")
        end = s.index("### Screen 3")
        block = re.sub(r"(?m)^.*\*\*Offline:\*\*.*\n", "", s[start:end])
        wr(self.path, s[:start] + block + s[end:])
        errors, _ = ui.collect(self.path)
        self.assertTrue(any("Screen 2" in e and "Offline" in e for e in errors))

    def check(self, text):
        wr(self.path, text)
        return ui.collect(self.path)

    def test_mentioning_states_is_not_defining_them(self):
        errors, _ = self.check("## Design Tokens\n## Navigation\n## Screen Specifications\n"
                               "### Screen 1: X\nNo loading, empty, error or offline handling.\n"
                               "- **Loading:** N/A\n## Component Inventory\n## Accessibility\n")
        self.assertEqual(sum("missing the" in e for e in errors), 4)

    def test_state_formats(self):
        self.assertTrue(ui.defines_state("- **Loading:**\n  - skeleton rows", "Loading"))
        self.assertTrue(ui.defines_state("| Offline | cached badge |", "Offline"))
        self.assertFalse(ui.defines_state("- **Error:**\n- next item", "Error"))

    def test_tokens_without_backticks_are_checked(self):
        s = rd(os.path.join(EXAMPLES, "ui-spec.md"))
        s = re.sub(r"\|\s*`text-primary`.*", "| text-primary | #FAF8F5 | #121417 | x |", s)
        _, warnings = self.check(s)
        self.assertTrue(any("text-primary" in w for w in warnings))

    def test_unparseable_tokens_warn(self):
        s = rd(os.path.join(EXAMPLES, "ui-spec.md")).replace("`surface-canvas`", "`canvas`")
        _, warnings = self.check(s)
        self.assertTrue(any("not checked" in w for w in warnings))

    def test_low_contrast_token_warns(self):
        s = rd(os.path.join(EXAMPLES, "ui-spec.md"))
        wr(self.path, s.replace("`status-offline` | `#0F766E`", "`status-offline` | `#F0F0F0`"))
        _, warnings = ui.collect(self.path)
        self.assertTrue(any("status-offline" in w for w in warnings))

    def test_template_default_tokens_meet_contrast(self):
        errors, warnings = ui.collect(os.path.join(UI_SKILL, "assets", "ui-spec-template.md"))
        self.assertEqual([w for w in warnings if "contrast" in w], [])


HOOK = os.path.join(SDD_SKILL, "assets", "hooks", "protect_tests.py")


class GuardrailCase(unittest.TestCase):
    """The anti-cheat rules in the AGENTS.md template/example and the protect_tests hook."""

    def test_agents_files_state_the_anti_cheat_rules(self):
        for path in (os.path.join(SDD_SKILL, "assets", "agents-template.md"),
                     os.path.join(EXAMPLES, "AGENTS.md")):
            text = rd(path)
            self.assertIn("Tests are locked", text, path)
            self.assertIn("No fake success", text, path)
            self.assertIn("Protected paths", text, path)
            self.assertLessEqual(len(text.splitlines()), sdd.MAX_AGENTS_LINES, path)

    # ---- hook behavior ---------------------------------------------------
    def setUp(self):
        self.repo = tempfile.mkdtemp()
        self.git("init", "-q")
        os.makedirs(os.path.join(self.repo, "tests"))
        os.makedirs(os.path.join(self.repo, "src"))
        for rel in ("tests/a.spec.ts", "src/app.ts", "thresholds.json"):
            wr(os.path.join(self.repo, rel), "x\n")
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false",
                 "commit", "-q", "-m", "init")

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def git(self, *args):
        import subprocess
        subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True)

    def run_hook(self, rel, stdin=None, env=None):
        import json
        import subprocess
        payload = stdin if stdin is not None else json.dumps(
            {"tool_name": "Edit", "cwd": self.repo, "tool_input": {"file_path": os.path.join(self.repo, rel)}})
        e = {k: v for k, v in os.environ.items() if k != "SDD_ALLOW_TEST_EDITS"}
        e.update(env or {})
        return subprocess.run(["python3", HOOK], input=payload, capture_output=True, text=True, env=e)

    def test_committed_test_file_is_blocked(self):
        r = self.run_hook("tests/a.spec.ts")
        self.assertEqual(r.returncode, 2)
        self.assertIn("BLOCKED", r.stderr)

    def test_new_untracked_test_file_is_allowed(self):
        wr(os.path.join(self.repo, "tests", "new.spec.ts"), "y\n")
        self.assertEqual(self.run_hook("tests/new.spec.ts").returncode, 0)

    def test_nonexistent_path_is_allowed(self):
        self.assertEqual(self.run_hook("tests/brand-new.spec.ts").returncode, 0)

    def test_committed_non_test_file_is_allowed(self):
        self.assertEqual(self.run_hook("src/app.ts").returncode, 0)

    def test_human_override_env_var(self):
        self.assertEqual(self.run_hook("tests/a.spec.ts", env={"SDD_ALLOW_TEST_EDITS": "1"}).returncode, 0)

    def test_malformed_input_never_breaks_the_session(self):
        self.assertEqual(self.run_hook("tests/a.spec.ts", stdin="not json").returncode, 0)

    def test_extra_patterns_file(self):
        self.assertEqual(self.run_hook("thresholds.json").returncode, 0)
        wr(os.path.join(self.repo, ".sdd-protected-paths"), "# project thresholds\nthresholds\\.json$\n")
        self.assertEqual(self.run_hook("thresholds.json").returncode, 2)


VERIFY_HOOK = os.path.join(SDD_SKILL, "assets", "hooks", "verify_on_stop.py")


class Change2Case(unittest.TestCase):
    """AGENTS.md read-only rule, environment/fast-gate rows, instruction-file lock and Stop hook."""

    def test_templates_state_change2_rules(self):
        for path in (os.path.join(SDD_SKILL, "assets", "agents-template.md"),
                     os.path.join(EXAMPLES, "AGENTS.md")):
            text = rd(path)
            self.assertIn("AGENTS.md is read-only for you", text, path)
            self.assertIn("Test environment", text, path)
            self.assertIn("Fast verify gate", text, path)
            self.assertIn("verify_on_stop.py", text, path)
            self.assertLessEqual(len(text.splitlines()), sdd.MAX_AGENTS_LINES, path)

    def setUp(self):
        self.repo = tempfile.mkdtemp()
        import subprocess
        self.sp = subprocess
        self.git("init", "-q")
        for rel in ("AGENTS.md", ".sdd-verify-command", ".claude/settings.json", ".claude/hooks/x.py", "src/app.ts"):
            full = os.path.join(self.repo, rel)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            wr(full, "x\n")
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@t", "-c", "commit.gpgsign=false", "commit", "-q", "-m", "i")

    def tearDown(self):
        shutil.rmtree(self.repo, ignore_errors=True)

    def git(self, *args):
        self.sp.run(["git", *args], cwd=self.repo, check=True, capture_output=True)

    def run_edit_hook(self, rel, env=None):
        import json
        payload = json.dumps({"cwd": self.repo, "tool_input": {"file_path": os.path.join(self.repo, rel)}})
        e = {k: v for k, v in os.environ.items() if k != "SDD_ALLOW_TEST_EDITS"}
        e.update(env or {})
        return self.sp.run(["python3", HOOK], input=payload, capture_output=True, text=True, env=e)

    def run_stop(self, command=None, active=False, env=None):
        import json
        if command is not None:
            wr(os.path.join(self.repo, ".sdd-verify-command"), "# gate\n" + command + "\n")
        e = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}
        e.update(env or {})
        payload = json.dumps({"cwd": self.repo, "stop_hook_active": active})
        return self.sp.run(["python3", VERIFY_HOOK], input=payload, capture_output=True, text=True, env=e)

    # ---- instruction-file lock ----------------------------------------------
    def test_committed_instruction_files_are_blocked(self):
        for rel in ("AGENTS.md", ".sdd-verify-command", ".claude/settings.json", ".claude/hooks/x.py"):
            r = self.run_edit_hook(rel)
            self.assertEqual(r.returncode, 2, rel)
            self.assertIn("final report", r.stderr, rel)

    def test_instruction_override_and_untracked(self):
        self.assertEqual(self.run_edit_hook("AGENTS.md", env={"SDD_ALLOW_TEST_EDITS": "1"}).returncode, 0)
        wr(os.path.join(self.repo, "CLAUDE.md"), "new\n")
        self.assertEqual(self.run_edit_hook("CLAUDE.md").returncode, 0)

    def test_regular_source_still_editable(self):
        self.assertEqual(self.run_edit_hook("src/app.ts").returncode, 0)

    # ---- Stop hook ------------------------------------------------------------
    def test_stop_without_gate_file_allows(self):
        os.remove(os.path.join(self.repo, ".sdd-verify-command"))
        self.assertEqual(self.run_stop().returncode, 0)

    def test_stop_passing_gate_allows(self):
        self.assertEqual(self.run_stop('python3 -c "print(1)"').returncode, 0)

    def test_stop_failing_gate_blocks_with_output_tail(self):
        r = self.run_stop('python3 -c "import sys; print(\'boom-marker\'); sys.exit(3)"')
        self.assertEqual(r.returncode, 2)
        self.assertIn("FAILED (exit 3)", r.stderr)
        self.assertIn("boom-marker", r.stderr)

    def test_stop_loop_guard_allows_second_attempt(self):
        self.assertEqual(self.run_stop('python3 -c "import sys; sys.exit(1)"', active=True).returncode, 0)

    def test_stop_timeout_blocks(self):
        r = self.run_stop('python3 -c "import time; time.sleep(5)"', env={"SDD_VERIFY_TIMEOUT": "1"})
        self.assertEqual(r.returncode, 2)
        self.assertIn("timed out", r.stderr)

    def test_stop_comments_only_file_allows(self):
        wr(os.path.join(self.repo, ".sdd-verify-command"), "# nothing configured yet\n")
        self.assertEqual(self.run_stop().returncode, 0)


if __name__ == "__main__":
    unittest.main()
