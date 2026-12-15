import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing, redirect_stderr
from pathlib import Path
from types import SimpleNamespace
from unittest import mock


SCRIPT_PATH = (
    Path(__file__).parents[1]
    / "skills"
    / "usw-initialize-project"
    / "scripts"
    / "init_usw.py"
)
SPEC = importlib.util.spec_from_file_location("init_usw", SCRIPT_PATH)
INIT_USW = importlib.util.module_from_spec(SPEC)
assert SPEC.loader is not None
SPEC.loader.exec_module(INIT_USW)


def t01_tree(project):
    return [(str(p.relative_to(project)), "dir" if p.is_dir() else "file", None if p.is_dir() else p.read_bytes())
            for p in sorted(project.rglob("*"))]


class InitializeUswTests(unittest.TestCase):
    def assert_config_rejected(self, body, reason, directories=()):
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw)
            for name in directories:
                (project / name).mkdir(parents=True)
            (project / "usw.yaml").write_text("schema_version: 1\n" + body, encoding="utf-8")
            before = t01_tree(project)
            for check in (INIT_USW.load_config, INIT_USW.initialize_usw):
                with self.subTest(check=check.__name__):
                    with self.assertRaisesRegex(INIT_USW.ConfigError, reason) as caught:
                        check(project)
                    self.assertEqual(reason.partition(":")[0], caught.exception.code)
                    self.assertEqual(before, t01_tree(project))

    def test_quoted_keys_are_decoded_before_lookup(self):
        body = """'schema_version': 1
"flows":
  'root': custom
"notes: one":
  "handoff": false
"""
        config = INIT_USW.parse_config(body)
        self.assertEqual("custom", config.flow_root)
        self.assertTrue(config.handoff)

    def test_quoted_keys_are_decoded_before_duplicate_check(self):
        for duplicate in (
            'handoff: true\n"handoff": false',
            '"handoff": false\nhandoff: true',
            r'"hand\u006fff": true' + "\nhandoff: false",
            "flows:\n  'root': one\n  root: two",
            'flows:\n  root: one\n  "root": two',
        ):
            with self.subTest(duplicate=duplicate):
                self.assert_config_rejected(duplicate, "invalid_config: duplicate key")

    def test_quoted_keys_cannot_hide_provider(self):
        self.assert_config_rejected(
            "'artifacts':\n  \"provider\": legacy", r"invalid_config: artifacts\.provider"
        )

    def test_quoted_bom_and_unsupported_yaml_forms(self):
        body = '\ufeff"handoff": false\nschema_version: 1\n'
        config = INIT_USW.parse_config(body)
        self.assertFalse(config.handoff)
        self.assertEqual(body, config.raw_content)
        with self.assertRaisesRegex(INIT_USW.ConfigError, "duplicate key"):
            INIT_USW.parse_config(body + "handoff: true\n")

    def test_quoted_decorated_keys_and_values_fail_before_mutation(self):
        for body in ('!!str "handoff": false', '&a "handoff": false',
                     'flows:\n  root: !!str "custom"', 'flows:\n  root: "x"\x1f#note',
                     '# note\u2028handoff: false', 'handoff: false\n# note\x85flows:'):
            with self.subTest(body=body):
                self.assert_config_rejected(body, "invalid_config: .*line [23]")

    def test_quoted_keys_with_invalid_syntax_are_rejected(self):
        for key in ('"handoff', "'handoff\"", '"handoff"extra', r'"hand\off"',
                    r'"x\u0000"', r'"x\ud800"'):
            with self.subTest(key=key):
                self.assert_config_rejected(f"{key}: false", "invalid_config: .*line 2")

    def test_quoted_values_create_the_decoded_root(self):
        for value, expected in (
            ("'team''s flows' # comment", "team's flows"),
            (r'"team\u0020flows"', "team flows"),
            (r'"team\\flow # 1" # ignored', "team/flow # 1"),
        ):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as raw:
                project = Path(raw)
                config = project / "usw.yaml"
                config.write_text(f"schema_version: 1\nflows:\n  root: {value}\n", encoding="utf-8")
                original = config.read_bytes()
                INIT_USW.initialize_usw(project)
                self.assertTrue((project / expected / "examples/chat-review.md").is_file())
                self.assertEqual(original, config.read_bytes())

    def test_quoted_values_reject_invalid_escapes_and_unpaired_quotes(self):
        for value in ('"unfinished', "'unfinished", '"x" more', "'team's'", '"x"#y',
                      r'"bad\q"', r'"bad\u12"', r'"bad\u0000"', r'"bad\ud800"'):
            with self.subTest(value=value):
                self.assert_config_rejected(f"flows:\n  root: {value}", "invalid_config: .*line 3")

    def test_quoted_values_and_keys_in_fallback_match_parser_examples(self):
        fallback = SCRIPT_PATH.parents[1] / "references/llm-fallback.md"
        text = fallback.read_text(encoding="utf-8")
        for token in ('"handoff": false', "'team''s flows'", r'"team\u0020flows"', "invalid_config"):
            self.assertIn(token, text)

    def test_rejects_nested_mapping_below_scalar_before_initialization(self):
        for body in ("notes: |\n  handoff: false\n", "notes: ordinary text\n  handoff: false\n"):
            with self.subTest(body=body), tempfile.TemporaryDirectory(prefix="usw-t01-") as raw:
                project = Path(raw)
                (project / "usw.yaml").write_text("schema_version: 1\n" + body, encoding="utf-8")
                before = (project / "usw.yaml").read_bytes()
                with self.assertRaises(INIT_USW.ConfigError) as error:
                    INIT_USW.load_config(project)
                self.assertEqual("invalid_config", error.exception.code)
                self.assertEqual(before, (project / "usw.yaml").read_bytes())
                self.assertEqual(["usw.yaml"], sorted(p.name for p in project.iterdir()))

    def test_t01_invalid_matrix_preserves_full_initializer_tree(self):
        cases = ("notes: |\n  handoff: false\n", "notes: >\n  flows:\n    root: embedded-text\n",
                 "notes: |- # comment\n  handoff: false\n", "notes: >+\n  handoff: false\n",
                 "notes: |2\n  handoff: false\n", "notes: ordinary text\n  handoff: false\n",
                 "notes: ordinary text\n  flows:\n    root: embedded-text\n")
        for initialized in (False, True):
            for body in cases:
                with self.subTest(initialized=initialized, body=body), tempfile.TemporaryDirectory(prefix="usw-t01-") as raw:
                    project = Path(raw)
                    if initialized:
                        INIT_USW.initialize_usw(project)
                    (project / "sentinel").write_bytes(b"preserve\x00bytes")
                    (project / "usw.yaml").write_text("schema_version: 1\n" + body, encoding="utf-8")
                    before = t01_tree(project)
                    with self.assertRaises(INIT_USW.ConfigError) as error:
                        INIT_USW.load_config(project)
                    self.assertEqual("invalid_config", error.exception.code)
                    result = subprocess.run([sys.executable, "-B", str(SCRIPT_PATH), str(project)], capture_output=True, text=True)
                    self.assertNotEqual(0, result.returncode)
                    self.assertIn("invalid_config", result.stderr)
                    self.assertEqual(before, t01_tree(project))

    def test_t01_valid_unknown_values_and_mapping_keep_effective_configuration(self):
        nested = "notes:\n  handoff: false\n  flows:\n    root: embedded-text\n"
        cases = (("notes: ordinary text\n", True, "usw/flows"),
                 (nested, True, "usw/flows"),
                 (nested + "# sibling\n\nhandoff: false\n", False, "usw/flows"),
                 (nested + "artifacts:\n  root: custom/artifacts\nflows:\n  root: custom/flows\nreviews:\n  root: custom/reviews\n", True, "custom/flows"),
                 ('notes: "|" # quoted value\n', True, "usw/flows"),
                 ("notes: '>+'\nnext: ordinary\n", True, "usw/flows"))
        for body, handoff, flow_root in cases:
            with self.subTest(body=body), tempfile.TemporaryDirectory(prefix="usw-t01-") as raw:
                project = Path(raw)
                content = "schema_version: 1\n" + body
                (project / "usw.yaml").write_text(content, encoding="utf-8")
                config = INIT_USW.load_config(project)
                self.assertEqual((handoff, flow_root, content), (config.handoff, config.flow_root, config.raw_content))
                with mock.patch.object(INIT_USW, "_existing_path_kind", wraps=INIT_USW._existing_path_kind) as checked, \
                     mock.patch.object(INIT_USW, "create_file", wraps=INIT_USW.create_file) as created:
                    INIT_USW.initialize_usw(project)
                if not handoff:
                    for call in (*checked.call_args_list, *created.call_args_list):
                        self.assertNotIn("HANDOFF.md", str(call.args))
                        self.assertNotIn("handoffs", str(call.args))
                examples = project / flow_root / "examples"
                self.assertEqual(set(INIT_USW.FLOW_EXAMPLE_PATHS) | {INIT_USW.FLOW_EXAMPLE_README}, {p.name for p in examples.iterdir()})
                self.assertEqual(handoff, (project / ".usw/HANDOFF.md").exists())
                self.assertFalse((project / "embedded-text").exists())
                before = t01_tree(project)
                INIT_USW.initialize_usw(project)
                self.assertEqual(before, t01_tree(project))

    def test_t01_shared_authoring_and_handoff_use_config_and_resolve_uses_supplied_root(self):
        runner = SCRIPT_PATH.parents[2] / "usw-run-flow/scripts/run_flow.py"
        handoff = SCRIPT_PATH.parents[2] / "usw-manage-handoff/scripts/handoff_state.py"
        with tempfile.TemporaryDirectory(prefix="usw-t01-") as raw:
            project = Path(raw).resolve()
            (project / "usw.yaml").write_text("schema_version: 1\nflows:\n  root: custom/flows\n", encoding="utf-8")
            INIT_USW.initialize_usw(project)
            flow = project / "custom/flows/review.md"
            flow.write_text("# review\n", encoding="utf-8")
            commands = ([sys.executable, "-B", str(runner), "prepare-write", str(project), "review", "--origin", "shared"],
                        [sys.executable, "-B", str(handoff), "show", str(project)])
            for body in ("notes: |\n  handoff: false\n", "notes: >\n  flows:\n    root: embedded-text\n"):
                (project / "usw.yaml").write_text("schema_version: 1\n" + body, encoding="utf-8")
                before = t01_tree(project)
                for command in commands:
                    result = subprocess.run(command, capture_output=True, text=True)
                    self.assertEqual(2, result.returncode)
                    self.assertIn("invalid_config", result.stderr)
                    self.assertEqual(before, t01_tree(project))
            (project / "usw.yaml").write_text("schema_version: 1\nnotes:\n  handoff: false\nflows:\n  root: custom/flows\n", encoding="utf-8")
            # The pathname backend keeps the lock file after releasing it.
            (project / ".usw/.lock").touch()
            before = t01_tree(project)
            author = subprocess.run(commands[0], capture_output=True, text=True, check=True)
            self.assertEqual(str(flow), json.loads(author.stdout)["path"])
            subprocess.run(commands[1], capture_output=True, text=True, check=True)
            resolved = subprocess.run([sys.executable, "-B", str(runner), "resolve", str(project), str(flow.parent), "review", "T01 input", "--origin", "shared"], capture_output=True, text=True, check=True)
            result = json.loads(resolved.stdout)
            self.assertEqual((str(flow), "shared", "T01 input"), (result["path"], result["origin"], result["input"]))
            self.assertEqual(before, t01_tree(project))

    def test_inline_comments_and_normalized_roots_drive_initialization(self):
        for value, expected in (
            ("x # comment", "x"),
            (r"usw\flows", "usw/flows"),
            ("'x # literal' # comment", "x # literal"),
            ('"x # literal" # comment', "x # literal"),
            ("x#literal", "x#literal"),
        ):
            with self.subTest(value=value), tempfile.TemporaryDirectory() as raw:
                project = Path(raw).resolve()
                content = f"schema_version: 1 # version\nhandoff: false # disabled\nflows: # roots\n  root: {value}\n"
                config_path = project / "usw.yaml"
                config_path.write_text(content, encoding="utf-8")
                config = INIT_USW.load_config(project)
                self.assertEqual(expected, config.flow_root)
                self.assertEqual(content, config.raw_content)
                INIT_USW.initialize_usw(project)
                self.assertTrue((project / expected / "examples/chat-review.md").is_file())
                self.assertEqual(content, config_path.read_text(encoding="utf-8"))
                self.assertFalse((project / ".usw/HANDOFF.md").exists())
                if Path(value).parts != Path(expected).parts:
                    self.assertFalse((project / value).exists())

    def test_v1_defaults_include_project_owned_roots(self):
        config = INIT_USW.default_config()

        self.assertEqual(1, config.schema_version)
        self.assertEqual("usw", config.artifact_root)
        self.assertEqual("usw/flows", config.flow_root)
        self.assertEqual("usw/reviews", config.review_root)
        self.assertTrue(config.handoff)
        self.assertEqual(
            "schema_version: 1\n"
            "handoff: true\n"
            "artifacts:\n"
            "  root: usw\n"
            "flows:\n"
            "  root: usw/flows\n"
            "reviews:\n"
            "  root: usw/reviews\n",
            INIT_USW.render_default_config(),
        )

    def test_parse_config_preserves_unknown_fields_and_defaults(self):
        content = (
            "schema_version: 1\n"
            "future:\n"
            "  behavior: retained\n"
        )

        config = INIT_USW.parse_config(content)

        self.assertEqual("usw", config.artifact_root)
        self.assertEqual("usw/flows", config.flow_root)
        self.assertEqual("usw/reviews", config.review_root)
        self.assertTrue(config.handoff)
        self.assertEqual(content, config.raw_content)

    def test_handoff_accepts_only_boolean_and_defaults_true(self):
        self.assertTrue(INIT_USW.parse_config("schema_version: 1\n").handoff)
        self.assertFalse(
            INIT_USW.parse_config("schema_version: 1\nhandoff: false\n").handoff
        )
        for value in ('"false"', "'true'", "1", "yes", ""):
            content = f"schema_version: 1\nhandoff: {value}\n"
            with self.subTest(value=value), self.assertRaisesRegex(
                INIT_USW.ConfigError, "handoff must be a boolean"
            ):
                INIT_USW.parse_config(content)

    def test_legacy_refinement_root_is_ignored_without_mutation(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            legacy = project / "shared/refinements/example/session.md"
            legacy.parent.mkdir(parents=True)
            legacy.write_text("legacy bytes\n", encoding="utf-8", newline="\n")
            before = legacy.read_bytes()
            (project / "usw.yaml").write_text(
                "schema_version: 1\n"
                "refinement:\n  root: shared/refinements\n",
                encoding="utf-8",
            )

            config = INIT_USW.load_config(project)
            completed = subprocess.run(
                [sys.executable, str(SCRIPT_PATH), str(project)],
                check=True,
                capture_output=True,
                text=True,
            )

            self.assertFalse(hasattr(config, "legacy_refinement_root"))
            self.assertNotIn("refinement.root", completed.stdout)
            self.assertEqual(before, legacy.read_bytes())
            self.assertFalse((project / ".usw/refinements").exists())

    def test_rejects_unsupported_schema_and_removed_provider(self):
        with self.assertRaises(INIT_USW.ConfigError) as schema_error:
            INIT_USW.parse_config("schema_version: 2\n")
        self.assertEqual("unsupported_schema_version", schema_error.exception.code)

        with self.assertRaises(INIT_USW.ConfigError) as provider_error:
            INIT_USW.parse_config(
                "schema_version: 1\nartifacts:\n  provider: legacy\n"
            )
        self.assertEqual("invalid_config", provider_error.exception.code)

    def test_drive_absolute_relative_and_unc_roots_fail_before_writes(self):
        for field in ("artifacts", "flows", "reviews"):
            for value in ("C:/work", r"C:\work", "C:work", "d:", r"\\server\share",
                          "//server/share", "/work", r"\work", "./C:work", "inside/D:/outside"):
                with self.subTest(field=field, value=value):
                    self.assert_config_rejected(f"{field}:\n  root: {value}", "invalid_root")

    def test_drive_check_accepts_relative_windows_separators(self):
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw)
            (project / "usw.yaml").write_text(
                "schema_version: 1\nflows:\n  root: team\\flows\n"
                "artifacts:\n  root: team\\artifacts\nreviews:\n  root: team\\reviews\n",
                encoding="utf-8",
            )
            config = INIT_USW.load_config(project)
            self.assertEqual(("team/flows", "team/artifacts", "team/reviews"),
                             (config.flow_root, config.artifact_root, config.review_root))
            INIT_USW.initialize_usw(project)
            self.assertTrue((project / "team/flows/examples/chat-review.md").is_file())

    def test_root_case_conflicts_follow_the_project_volume(self):
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw)
            (project / "usw.yaml").touch()
            ignores_case = (project / "USW.YAML").exists()
        for body, directories in (
            ("flows:\n  root: .GiT", (".git",)),
            ("flows:\n  root: .USW/flows", ()),
            ("flows:\n  root: Team\nreviews:\n  root: TEAM", ()),
            ("flows:\n  root: team/review\nreviews:\n  root: TEAM", ("team",)),
            ("artifacts:\n  root: Data\nflows:\n  root: data", ()),
            ("artifacts:\n  root: Data/sub\nflows:\n  root: data", ()),
        ):
            with self.subTest(body=body):
                if ignores_case:
                    self.assert_config_rejected(body, "conflicting_roots", directories)
                else:
                    with tempfile.TemporaryDirectory() as raw:
                        project = Path(raw)
                        for name in directories:
                            (project / name).mkdir()
                        config = INIT_USW.parse_config("schema_version: 1\n" + body)
                        self.assertEqual(config, INIT_USW.validate_config(project, config))

    def test_root_unicode_aliases_rejected_before_first_creation(self):
        with tempfile.TemporaryDirectory() as raw:
            (Path(raw) / "Café").mkdir()
            if not (Path(raw) / "Cafe\u0301").exists():
                self.skipTest("volume distinguishes Unicode normalization forms")
        self.assert_config_rejected("flows:\n  root: Café\nreviews:\n  root: Cafe\u0301", "conflicting_roots")

    def test_root_aliases_compare_existing_directory_identities(self):
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw).resolve()
            reserved = project / ".git"
            reserved.mkdir()
            alias = project / "other/alias"
            alias.mkdir(parents=True)
            (project / "usw.yaml").write_text(
                "schema_version: 1\nflows:\n  root: other/alias/generated\n", encoding="utf-8"
            )
            lstat = os.lstat

            def aliased(path, *args, **kwargs):
                return lstat(reserved if path == alias else path, *args, **kwargs)

            before = t01_tree(project)
            with mock.patch.object(INIT_USW.os, "lstat", side_effect=aliased):
                with self.assertRaisesRegex(INIT_USW.ConfigError, "conflicting_roots"):
                    INIT_USW.initialize_usw(project)
            self.assertEqual(before, t01_tree(project))

    def test_root_case_preserves_distinct_children_of_artifacts(self):
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw)
            (project / "usw.yaml").write_text(
                "schema_version: 1\nartifacts:\n  root: Team\n"
                "flows:\n  root: team/Flow\nreviews:\n  root: TEAM/Review\n",
                encoding="utf-8",
            )
            INIT_USW.initialize_usw(project)
            self.assertTrue((project / "team/Flow/examples/chat-review.md").is_file())
            self.assertFalse((project / "TEAM/Review").exists())

    def test_validation_accepts_standalone_namespace_containment(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)

            validated = INIT_USW.validate_config(project, INIT_USW.default_config())

            self.assertEqual("usw/reviews", validated.review_root)
            self.assertEqual([], list(project.iterdir()))

    def test_validation_rejects_unsafe_and_conflicting_roots_without_writes(self):
        invalid_contents = (
            "schema_version: 1\nartifacts:\n  root: /tmp/outside\n",
            "schema_version: 1\nartifacts:\n  root: ../outside\n",
            (
                "schema_version: 1\n"
                "reviews:\n  root: usw/flows\n"
            ),
            "schema_version: 1\nartifacts:\n  root: .git/generated\n",
            "schema_version: 1\nreviews:\n  root: .usw/reviews\n",
        )
        for content in invalid_contents:
            with self.subTest(content=content), tempfile.TemporaryDirectory() as directory:
                project = Path(directory)
                config = INIT_USW.parse_config(content)

                with self.assertRaises(INIT_USW.ConfigError):
                    INIT_USW.validate_config(project, config)

                self.assertEqual([], list(project.iterdir()))

    def test_validation_rejects_symlinked_managed_root_without_following_it(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            outside = Path(directory) / "outside"
            project.mkdir()
            outside.mkdir()
            os.symlink(outside, project / "usw")

            with self.assertRaisesRegex(INIT_USW.ConfigError, "symbolic link"):
                INIT_USW.validate_config(project, INIT_USW.default_config())

            self.assertEqual([], list(outside.iterdir()))

    def test_invalid_utf8_config_stops_init_without_writes_or_traceback(self):
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw)
            (project / "usw.yaml").write_bytes(b"schema_version: 1\n\xff")
            before = t01_tree(project)
            result = subprocess.run(
                [sys.executable, "-B", str(SCRIPT_PATH), raw], capture_output=True
            )
            self.assertEqual(1, result.returncode)
            self.assertIn(b"invalid_config", result.stderr)
            self.assertNotIn(b"Traceback", result.stderr)
            self.assertEqual(before, t01_tree(project))

    def test_load_config_does_not_rewrite_existing_content(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            config_path = project / "usw.yaml"
            content = (
                "# keep this comment\n"
                "schema_version: 1\n"
                "future:\n  value: untouched\n"
            )
            config_path.write_text(content, encoding="utf-8", newline="\n")

            config = INIT_USW.load_config(project)

            self.assertEqual(content, config.raw_content)
            self.assertEqual(content, config_path.read_text(encoding="utf-8"))

    @unittest.skipUnless(os.supports_dir_fd, "requires descriptor-relative writes")
    def test_init_parent_swap_at_creation_cannot_redirect_open_or_mkdir(self):
        for operation, parent, leaf in (
            ("open", ".usw", ".gitignore"),
            ("mkdir", "usw/flows", "examples"),
        ):
            with self.subTest(operation=operation), tempfile.TemporaryDirectory() as raw:
                project = Path(raw).resolve() / "project"
                outside = project.parent / "outside"
                outside.mkdir()
                (outside / "sentinel").write_bytes(b"keep")
                before = t01_tree(outside)
                directory = project / parent
                directory.mkdir(parents=True)
                moved = project / "moved"
                original = getattr(os, operation)

                def swap(path, *args, **kwargs):
                    if Path(path).name == leaf:
                        directory.rename(moved)
                        directory.symlink_to(outside, target_is_directory=True)
                    return original(path, *args, **kwargs)

                with mock.patch.object(os, operation, side_effect=swap):
                    with self.assertRaises(OSError):
                        INIT_USW.initialize_usw(project)
                self.assertTrue(directory.is_symlink())
                self.assertEqual(before, t01_tree(outside))

    def test_init_rechecks_open_parent_before_creating_a_missing_entry(self):
        for parent, name in ((".usw", ".gitignore"), ("usw/flows", "examples")):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as raw:
                project = Path(raw).resolve() / "project"
                directory = project / parent
                directory.mkdir(parents=True)
                moved = project.parent / "moved"
                original = INIT_USW._create_if_missing
                def swap(handle, entry, *args, **kwargs):
                    if entry == name:
                        directory.rename(moved)
                        directory.mkdir()
                    return original(handle, entry, *args, **kwargs)
                with mock.patch.object(INIT_USW, "_create_if_missing", swap):
                    with self.assertRaises(OSError):
                        INIT_USW.initialize_usw(project)
                self.assertEqual([], list(moved.iterdir()))
                self.assertEqual([], list(directory.iterdir()))

    def test_create_helpers_reject_parent_traversal_before_creating_directories(self):
        with tempfile.TemporaryDirectory() as raw:
            project = Path(raw) / "project"
            project.mkdir()
            before = t01_tree(Path(raw))
            for create, args in ((INIT_USW.create_directory, ()), (INIT_USW.create_file, ("bad",))):
                with self.subTest(create=create.__name__), self.assertRaises(OSError):
                    create(project, project / "tmp/../../outside", *args)
            self.assertEqual(before, t01_tree(Path(raw)))

    def test_init_rejects_reparse_points_even_for_lazy_roots_before_writing(self):
        access = INIT_USW.SAFE_ACCESS
        for name in ("usw.yaml", "review", ".usw"):
            with self.subTest(name=name), tempfile.TemporaryDirectory() as raw:
                root = Path(raw).resolve()
                (root / "review").mkdir()
                (root / ".usw").mkdir()
                (root / "usw.yaml").write_bytes(b"schema_version: 1\nreviews:\n  root: review\n")
                before = t01_tree(root)
                lstat = os.lstat

                def reparse(path, *args, **kwargs):
                    info = lstat(path, *args, **kwargs)
                    if path == root / name:
                        return SimpleNamespace(
                            st_mode=info.st_mode, st_dev=info.st_dev, st_ino=info.st_ino,
                            st_file_attributes=0x400,
                        )
                    return info

                with (
                    mock.patch.object(access, "supports_descriptor_relative_access", return_value=False),
                    mock.patch.object(access.stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0x400, create=True),
                    mock.patch.object(os, "lstat", side_effect=reparse),
                    self.assertRaisesRegex(OSError, "reparse point"),
                ):
                    INIT_USW.initialize_usw(root)
                self.assertEqual(before, t01_tree(root))

    def test_init_pathname_backend_preserves_existing_tree_on_repeat(self):
        access = INIT_USW.SAFE_ACCESS
        with (
            tempfile.TemporaryDirectory() as raw,
            mock.patch.object(access, "supports_descriptor_relative_access", return_value=False),
            mock.patch.object(access, "open_safe_directory", wraps=access.open_safe_directory) as opened,
        ):
            root = Path(raw)
            INIT_USW.initialize_usw(root)
            self.assertTrue(opened.called)
            (root / "usw/flows/examples/chat-review.md").write_bytes(b"user bytes")
            before = t01_tree(root)
            self.assertFalse(any(created for _, created in INIT_USW.initialize_usw(root)))
            self.assertEqual(before, t01_tree(root))

    def test_init_documents_the_pathname_limit(self):
        instructions = (SCRIPT_PATH.parents[1] / "SKILL.md").read_text(encoding="utf-8")
        for token in ("dir_fd", "Windows", "reparse point"):
            self.assertIn(token, instructions)

    def test_write_exclusive_cleans_only_its_own_incomplete_files(self):
        access = INIT_USW.SAFE_ACCESS
        native = access.supports_descriptor_relative_access()
        for descriptor in {native, False}:
            for fault in ("write", "flush", "fsync", "close"):
                with self.subTest(descriptor=descriptor, fault=fault), tempfile.TemporaryDirectory() as raw:
                    project = Path(raw)
                    sentinel = project / "keep"
                    sentinel.write_bytes(b"keep")
                    before = t01_tree(project)
                    fdopen, fsync = os.fdopen, os.fsync

                    def check(step):
                        if fault == step:
                            raise OSError(f"{step} failed")

                    def writer(*args, **kwargs):
                        handle = fdopen(*args, **kwargs)
                        wrapper = mock.MagicMock(wraps=handle)
                        wrapper.__enter__.return_value = wrapper

                        def finish(*_):
                            handle.close()
                            check("close")

                        wrapper.__exit__.side_effect = finish
                        wrapper.write.side_effect = lambda text: (handle.write(text), check("write"))
                        wrapper.flush.side_effect = lambda: (handle.flush(), check("flush"))
                        return wrapper

                    with (
                        mock.patch.object(access, "supports_descriptor_relative_access", return_value=descriptor),
                        closing(access.open_safe_directory(project)) as directory,
                        mock.patch.object(os, "fdopen", side_effect=writer),
                        mock.patch.object(os, "fsync", side_effect=lambda fd: (check("fsync"), fsync(fd))),
                        self.assertRaisesRegex(OSError, f"{fault} failed"),
                    ):
                        directory.write_exclusive("new", "text", 0o600)
                    self.assertEqual(before, t01_tree(project))

    def test_write_exclusive_preserves_replacement_and_reports_cleanup_failure(self):
        access = INIT_USW.SAFE_ACCESS
        for replace in (True, False):
            with self.subTest(replace=replace), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                path = root / "new"
                with closing(access.open_safe_directory(root)) as directory:
                    inspect = directory.entry_info

                    def substitute(name):
                        path.rename(root / "moved")
                        path.write_bytes(b"foreign")
                        return inspect(name)

                    fail = (mock.patch.object(directory, "entry_info", side_effect=substitute)
                            if replace else mock.patch.object(directory, "unlink", side_effect=OSError("busy")))
                    with (
                        fail,
                        mock.patch.object(os, "fsync", side_effect=OSError("sync failed")),
                        self.assertRaises(OSError) as raised,
                    ):
                        directory.write_exclusive(path.name, "partial", 0o600)
                    self.assertIn("sync failed", str(raised.exception))
                    self.assertIn(str(path), str(raised.exception))
                    self.assertEqual(b"foreign" if replace else b"partial", path.read_bytes())

    def test_partial_new_file_is_removed_and_retry_creates_complete_content(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            destination = project / "generated.md"
            real_fdopen = INIT_USW.os.fdopen

            class PartialWriter:
                def __init__(self, descriptor, *args, **kwargs):
                    self.handle = real_fdopen(descriptor, *args, **kwargs)

                def __enter__(self):
                    return self

                def __exit__(self, exc_type, exc_value, traceback):
                    self.handle.close()

                def write(self, content):
                    self.handle.write(content[:4])
                    self.handle.flush()
                    raise OSError("simulated write failure")

            with (
                mock.patch.object(INIT_USW.os, "fdopen", side_effect=PartialWriter),
                self.assertRaisesRegex(OSError, "simulated write failure"),
            ):
                INIT_USW.create_file(project, destination, "complete content\n")

            self.assertFalse(destination.exists())
            self.assertTrue(
                INIT_USW.create_file(project, destination, "complete content\n")
            )
            self.assertEqual(
                "complete content\n", destination.read_text(encoding="utf-8")
            )

    def test_initialization_copies_frontmatter_and_preserves_existing_example(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            existing = project / "usw/flows/examples/chat-review.md"
            existing.parent.mkdir(parents=True)
            existing.write_bytes(b"# Legacy user example\r\n")
            INIT_USW.initialize_usw(project)
            self.assertEqual(b"# Legacy user example\r\n", existing.read_bytes())
            for name in ("dev-test", "plan-small-steps", "refine-intent"):
                example = project / f"usw/flows/examples/{name}.md"
                self.assertTrue(example.read_bytes().startswith(f"---\nname: {name}\ndescription: ".encode()))
                self.assertEqual(INIT_USW.read_template(f"flows/examples/{name}.md"), example.read_text(encoding="utf-8"))

    def test_creates_standalone_workspace_and_local_state(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)

            results = INIT_USW.initialize_usw(project)
            expected_files = {
                ".usw/.gitignore",
                ".usw/HANDOFF.md",
                "usw.yaml",
                "usw/flows/examples/README.md",
                "usw/flows/examples/chat-review.md",
                "usw/flows/examples/dev-test.md",
                "usw/flows/examples/plan-small-steps.md",
                "usw/flows/examples/refine-intent.md",
            }
            actual_files = {
                path.relative_to(project).as_posix()
                for path in project.rglob("*")
                if path.is_file()
            }

            self.assertTrue(all(created for _, created in results))
            self.assertEqual(expected_files, actual_files)
            self.assertEqual(
                INIT_USW.render_default_config(),
                (project / "usw.yaml").read_text(encoding="utf-8"),
            )
            for name in (
                "chat-review.md",
                "dev-test.md",
                "plan-small-steps.md",
                "refine-intent.md",
                "README.md",
            ):
                example = project / "usw/flows/examples" / name
                self.assertEqual(
                    INIT_USW.read_template(f"flows/examples/{name}"),
                    example.read_text(encoding="utf-8"),
                )
            self.assertFalse((project / "usw/refinements").exists())
            self.assertFalse((project / ".usw/refinements").exists())
            self.assertFalse((project / "usw/changes").exists())
            self.assertFalse((project / "usw/reviews").exists())
            self.assertFalse((project / "usw/templates").exists())
            self.assertEqual(
                "*\n", (project / ".usw/.gitignore").read_text(encoding="utf-8")
            )
            handoff_content = (project / ".usw/HANDOFF.md").read_text(encoding="utf-8")
            self.assertIn("# Developer Handoff Router\n", handoff_content)
            self.assertIn("## Operations\n", handoff_content)
            self.assertIn("| No registered operations |", handoff_content)
            self.assertNotIn("- Status:", handoff_content)
            self.assertNotIn("| Subject | Role |", handoff_content)
            self.assertFalse((project / ".usw/handoffs").exists())

            self.assertFalse((project / "hello_world.py").exists())

    def test_uses_exact_project_root_inside_parent_git_repo(self):
        with tempfile.TemporaryDirectory() as directory:
            parent = Path(directory)
            (parent / ".git").mkdir()
            project = parent / "src" / "feature"
            project.mkdir(parents=True)

            results = INIT_USW.initialize_usw(project)

            for path, _ in results:
                self.assertTrue(path.is_relative_to(project.resolve()))
            self.assertEqual(project.resolve() / "usw.yaml", results[0][0])
            self.assertFalse((parent / "usw.yaml").exists())

    def test_second_initialization_is_idempotent(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            first_results = INIT_USW.initialize_usw(project)
            first_handoff = (project / ".usw" / "HANDOFF.md").read_text(
                encoding="utf-8"
            )

            second_results = INIT_USW.initialize_usw(project)

            self.assertTrue(all(created for _, created in first_results))
            self.assertTrue(all(not created for _, created in second_results))
            self.assertEqual(
                first_handoff,
                (project / ".usw" / "HANDOFF.md").read_text(encoding="utf-8"),
            )

    def test_reinitialization_restores_example_and_preserves_legacy_scenarios(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            INIT_USW.initialize_usw(project)
            flow_root = project / "usw/flows"
            examples = flow_root / "examples"
            chat_review = examples / "chat-review.md"
            dev_test = examples / "dev-test.md"
            chat_review.write_text("custom chat review\n", encoding="utf-8", newline="\n")
            dev_test.unlink()
            legacy = flow_root / "flow-scenario-analysis.md"
            legacy.write_text("legacy project scenario\n", encoding="utf-8", newline="\n")
            legacy_before = legacy.read_bytes()

            results = INIT_USW.initialize_usw(project)

            self.assertEqual(
                "custom chat review\n", chat_review.read_text(encoding="utf-8")
            )
            self.assertTrue(dev_test.is_file())
            self.assertEqual(legacy_before, legacy.read_bytes())
            created = {
                path.relative_to(project.resolve()).as_posix()
                for path, was_created in results
                if was_created
            }
            self.assertEqual({"usw/flows/examples/dev-test.md"}, created)

    def test_does_not_overwrite_existing_local_state(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            local_ignore_file = project / ".usw" / ".gitignore"
            local_ignore_file.parent.mkdir()
            local_ignore_file.write_text("existing ignore\n", encoding="utf-8", newline="\n")
            handoff_file = project / ".usw" / "HANDOFF.md"
            handoff_file.write_text("existing handoff\n", encoding="utf-8", newline="\n")

            results = INIT_USW.initialize_usw(project)

            self.assertFalse(results[-2][1])
            self.assertFalse(results[-1][1])
            self.assertEqual(
                "existing ignore\n", local_ignore_file.read_text(encoding="utf-8")
            )
            self.assertEqual(
                "existing handoff\n", handoff_file.read_text(encoding="utf-8")
            )

    def test_rejects_symlinked_local_state_without_writing_outside_project(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory) / "project"
            outside = Path(directory) / "outside"
            project.mkdir()
            outside.mkdir()
            os.symlink(outside, project / ".usw")

            with self.assertRaisesRegex(OSError, "symbolic links"):
                INIT_USW.initialize_usw(project)

            self.assertFalse((outside / ".gitignore").exists())
            self.assertFalse((outside / "HANDOFF.md").exists())
    def test_preserves_existing_ignore_without_enforcing_git_policy(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            subprocess.run(
                ["git", "init", "--quiet", str(project)],
                check=True,
                capture_output=True,
                text=True,
            )
            local_state = project / ".usw"
            local_state.mkdir()
            (local_state / ".gitignore").write_text("*.tmp\n", encoding="utf-8", newline="\n")

            INIT_USW.initialize_usw(project)

            self.assertEqual(
                "*.tmp\n",
                (local_state / ".gitignore").read_text(encoding="utf-8"),
            )
            self.assertTrue((local_state / "HANDOFF.md").exists())

    def test_accepts_existing_ignore_that_keeps_local_state_private(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            subprocess.run(
                ["git", "init", "--quiet", str(project)],
                check=True,
                capture_output=True,
                text=True,
            )
            local_state = project / ".usw"
            local_state.mkdir()
            (local_state / ".gitignore").write_text("*\n", encoding="utf-8", newline="\n")

            INIT_USW.initialize_usw(project)

            self.assertTrue((local_state / "HANDOFF.md").is_file())

    def test_preserves_tracked_local_handoff_without_enforcing_git_policy(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            subprocess.run(
                ["git", "init", "--quiet", str(project)],
                check=True,
                capture_output=True,
                text=True,
            )
            local_state = project / ".usw"
            local_state.mkdir()
            (local_state / ".gitignore").write_text("*\n", encoding="utf-8", newline="\n")
            handoff = local_state / "HANDOFF.md"
            handoff.write_text("existing handoff\n", encoding="utf-8", newline="\n")
            subprocess.run(
                ["git", "add", "--force", ".usw/HANDOFF.md"],
                cwd=project,
                check=True,
                capture_output=True,
                text=True,
            )

            INIT_USW.initialize_usw(project)

            self.assertEqual("existing handoff\n", handoff.read_text(encoding="utf-8"))

    def test_cli_failure_reports_partial_workspace_retry_guidance(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            stderr = io.StringIO()
            with (
                mock.patch.object(
                    INIT_USW,
                    "parse_args",
                    return_value=SimpleNamespace(project=project),
                ),
                mock.patch.object(
                    INIT_USW,
                    "initialize_usw",
                    side_effect=OSError("disk full"),
                ),
                redirect_stderr(stderr),
            ):
                return_code = INIT_USW.main()

            self.assertEqual(1, return_code)
            self.assertIn("may be partially initialized", stderr.getvalue())
            self.assertIn("rerun /usw-init", stderr.getvalue())
            self.assertIn("existing files will be preserved", stderr.getvalue())

    def test_local_state_is_ignored_but_standalone_config_is_visible_to_git(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            subprocess.run(
                ["git", "init", "--quiet", str(project)],
                check=True,
                capture_output=True,
                text=True,
            )

            INIT_USW.initialize_usw(project)

            result = subprocess.run(
                ["git", "status", "--short", "--untracked-files=all"],
                cwd=project,
                check=True,
                capture_output=True,
                text=True,
            )
            self.assertNotIn(".usw/", result.stdout)
            self.assertIn("usw.yaml", result.stdout)
            ignored = subprocess.run(
                [
                    "git", "check-ignore", "--quiet", "--no-index", "--",
                    ".usw/refinements/.privacy-check",
                ],
                cwd=project,
                check=False,
            )
            self.assertEqual(0, ignored.returncode)

    def test_renders_deterministic_empty_handoff_router(self):
        content = INIT_USW.render_handoff()

        self.assertEqual(
            "# Developer Handoff Router\n\n"
            "## Operations\n\n"
            "| Task | Flow | Status | Operation | Updated |\n"
            "|---|---|---|---|---|\n"
            "| No registered operations | — | — | — | — |\n\n"
            "## Cleanup\n\n"
            "Completed and failed operations remain visible until explicit cleanup.\n\n"
            "Remove all terminal operations: `/usw-handoff cleanup`\n\n"
            "Remove one operation: `/usw-handoff finish <operation-id>`\n",
            content,
        )

    def test_handoff_false_skips_existing_or_missing_state(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            (project / "usw.yaml").write_text(
                "schema_version: 1\nhandoff: false\n", encoding="utf-8"
            )

            results = INIT_USW.initialize_usw(project)

            self.assertFalse((project / ".usw/HANDOFF.md").exists())
            self.assertNotIn(
                ".usw/HANDOFF.md",
                {
                    path.relative_to(project.resolve()).as_posix()
                    for path, _ in results
                },
            )

            existing = project / ".usw/HANDOFF.md"
            existing.write_bytes(b"\xff user bytes")
            before = existing.read_bytes()
            INIT_USW.initialize_usw(project)
            self.assertEqual(before, existing.read_bytes())

    def test_enabling_handoff_creates_missing_generic_idle_state(self):
        with tempfile.TemporaryDirectory() as directory:
            project = Path(directory)
            config = project / "usw.yaml"
            config.write_text(
                "schema_version: 1\nhandoff: false\n", encoding="utf-8"
            )
            INIT_USW.initialize_usw(project)
            handoff = project / ".usw/HANDOFF.md"
            self.assertFalse(handoff.exists())

            config.write_text(
                "schema_version: 1\nhandoff: true\n", encoding="utf-8"
            )
            INIT_USW.initialize_usw(project)
            self.assertEqual(
                INIT_USW.render_handoff(),
                handoff.read_text(encoding="utf-8"),
            )
            self.assertFalse((project / ".usw/handoffs").exists())

if __name__ == "__main__":
    unittest.main()
