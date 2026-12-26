import tempfile
import unittest
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch

from tools import prepare_mkdocs


class FrontmatterTests(unittest.TestCase):
    def test_read_frontmatter_returns_mapping_and_body(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            note = Path(temporary_directory) / "lesson.md"
            note.write_text(
                "---\ntitle: Sample\ntopics:\n  - loops\n---\n# Lesson\n\nBody.\n",
                encoding="utf-8",
            )

            metadata, body = prepare_mkdocs.read_frontmatter(note)

            self.assertEqual(metadata, {"title": "Sample", "topics": ["loops"]})
            self.assertEqual(body, "# Lesson\n\nBody.\n")

    def test_read_frontmatter_rejects_non_mapping_yaml(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            note = Path(temporary_directory) / "lesson.md"
            note.write_text("---\n- first\n- second\n---\nBody\n", encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "must be a mapping"):
                prepare_mkdocs.read_frontmatter(note)


class NaturalSortTests(unittest.TestCase):
    def test_chapter_numbers_are_sorted_numerically(self):
        chapters = ["ch10_ch.md", "ch2_ch.md", "ch11_ch.md", "ch1_ch.md"]

        self.assertEqual(
            sorted(chapters, key=prepare_mkdocs.natural_sort_key),
            ["ch1_ch.md", "ch2_ch.md", "ch10_ch.md", "ch11_ch.md"],
        )


class ProblemMetadataTests(unittest.TestCase):
    def write_problem(self, temporary_directory, frontmatter):
        problem_directory = Path(temporary_directory) / "problem"
        problem_directory.mkdir()
        (problem_directory / "problem.md").write_text(
            f"---\n{frontmatter}---\nExplanation.\n", encoding="utf-8"
        )
        return problem_directory

    def test_problem_metadata_requires_all_required_fields(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            problem_directory = self.write_problem(
                temporary_directory,
                "title: Missing patterns\ndifficulty: easy\ntopics: loops\n",
            )

            with self.assertRaisesRegex(ValueError, "missing required metadata: patterns"):
                prepare_mkdocs.problem_metadata(problem_directory)

    def test_problem_metadata_rejects_invalid_difficulty(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            problem_directory = self.write_problem(
                temporary_directory,
                "title: Invalid\ndifficulty: expert\ntopics: arithmetic\npatterns: direct-formula\ntechniques: []\n",
            )

            with self.assertRaisesRegex(ValueError, "invalid difficulty: expert"):
                prepare_mkdocs.problem_metadata(problem_directory)

    def test_problem_metadata_normalizes_scalar_and_list_values(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            problem_directory = self.write_problem(
                temporary_directory,
                """title: Normalized
difficulty: MEDIUM
topics: arithmetic
patterns:
  - direct-formula
  - quotient-remainder
techniques: integer-division
prerequisites:
  - arrays
pitfalls: off-by-one
""",
            )

            metadata, body = prepare_mkdocs.problem_metadata(problem_directory)

            self.assertEqual(metadata["difficulty"], "medium")
            self.assertEqual(metadata["topics"], ["arithmetic"])
            self.assertEqual(metadata["patterns"], ["direct-formula", "quotient-remainder"])
            self.assertEqual(metadata["techniques"], ["integer-division"])
            self.assertEqual(metadata["prerequisites"], ["arrays"])
            self.assertEqual(metadata["pitfalls"], ["off-by-one"])
            self.assertEqual(body, "Explanation.\n")

    def test_problem_metadata_accepts_explicit_unrated_difficulty(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            problem_directory = self.write_problem(
                temporary_directory,
                "title: Legacy\ndifficulty: unrated\ntopics: arithmetic\npatterns: []\ntechniques: []\n",
            )

            metadata, _ = prepare_mkdocs.problem_metadata(problem_directory)

            self.assertEqual(metadata["difficulty"], "unrated")

    def test_problem_metadata_enforces_controlled_taxonomy(self):
        cases = (
            ("topics: arrays", "is an alias; use canonical tag 'array'"),
            ("topics: mystery-topic", "Unknown topics tag"),
            ("topics: lower-bound", "belongs in techniques, not topics"),
            ("topics: [array, array]", "contains duplicate tags"),
            ("topics: [array, string, stack, queue]", "between 1 and 3 tags"),
            ("topics: []", "between 1 and 3 tags"),
        )
        for topics, message in cases:
            with self.subTest(topics=topics):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    problem_directory = self.write_problem(
                        temporary_directory,
                        f"title: Invalid\ndifficulty: easy\n{topics}\npatterns: []\ntechniques: []\n",
                    )
                    with self.assertRaisesRegex(ValueError, message):
                        prepare_mkdocs.problem_metadata(problem_directory)


class PerFileProblemMetadataTests(unittest.TestCase):
    def make_directory(self, temporary_directory, manifest, sources=("sample.py",)):
        directory = Path(temporary_directory) / "exercises"
        directory.mkdir()
        for source in sources:
            (directory / source).write_text("print(1)\n", encoding="utf-8")
        (directory / "_problems.yml").write_text(manifest, encoding="utf-8")
        return directory

    def test_manifest_metadata_is_shared_by_cpp_and_python_with_the_same_stem(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = self.make_directory(
                temporary_directory,
                """sample:
  title: Shared Exercise
  difficulty: medium
  topics: array
  patterns:
    - direct-formula
  techniques: integer-division
""",
                sources=("sample.cpp", "sample.py"),
            )

            metadata = prepare_mkdocs.per_file_problem_metadata(directory)

            self.assertEqual(list(metadata), ["sample"])
            self.assertEqual(metadata["sample"]["title"], "Shared Exercise")
            self.assertEqual(metadata["sample"]["topics"], ["array"])
            self.assertEqual(metadata["sample"]["techniques"], ["integer-division"])

    def test_manifest_normalizes_an_unquoted_integer_key_to_a_source_stem(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = self.make_directory(
                temporary_directory,
                """101:
  title: Numeric Exercise
  difficulty: easy
  topics: arithmetic
  patterns: direct-formula
  techniques: []
""",
                sources=("101.py",),
            )

            metadata = prepare_mkdocs.per_file_problem_metadata(directory)

            self.assertEqual(list(metadata), ["101"])
            self.assertEqual(metadata["101"]["title"], "Numeric Exercise")

    def test_manifest_rejects_invalid_key_types_and_normalized_collisions(self):
        cases = (
            (
                "true:\n  title: Invalid\n  difficulty: easy\n  topics: loops\n  patterns: simulation\n",
                "Manifest key True.*must be a string or integer",
            ),
            (
                "1.5:\n  title: Invalid\n  difficulty: easy\n  topics: loops\n  patterns: simulation\n",
                "Manifest key 1.5.*must be a string or integer",
            ),
            (
                """101:
  title: First
  difficulty: easy
  topics: arithmetic
  patterns: direct-formula
  techniques: []
"101":
  title: Second
  difficulty: medium
  topics: arithmetic
  patterns: quotient-remainder
  techniques: []
""",
                "duplicate source stem after key normalization: 101",
            ),
        )
        for manifest, message in cases:
            with self.subTest(manifest=manifest):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    directory = self.make_directory(
                        temporary_directory, manifest, sources=("101.py",)
                    )
                    with self.assertRaisesRegex(ValueError, message):
                        prepare_mkdocs.per_file_problem_metadata(directory)

    def test_manifest_rejects_malformed_root_and_entry(self):
        cases = (
            ("- not\n- a mapping\n", "Manifest .* must be a mapping"),
            ("sample:\n  - not a mapping\n", "Entry 'sample'.* must be a mapping"),
        )
        for manifest, message in cases:
            with self.subTest(manifest=manifest):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    directory = self.make_directory(temporary_directory, manifest)
                    with self.assertRaisesRegex(ValueError, message):
                        prepare_mkdocs.per_file_problem_metadata(directory)

    def test_manifest_reuses_required_fields_and_difficulty_validation(self):
        cases = (
            (
                "sample:\n  title: Missing\n  difficulty: easy\n  topics: loops\n",
                "missing required metadata: patterns",
            ),
            (
                "sample:\n  title: Invalid\n  difficulty: expert\n  topics: arithmetic\n  patterns: direct-formula\n  techniques: []\n",
                "invalid difficulty: expert",
            ),
        )
        for manifest, message in cases:
            with self.subTest(manifest=manifest):
                with tempfile.TemporaryDirectory() as temporary_directory:
                    directory = self.make_directory(temporary_directory, manifest)
                    with self.assertRaisesRegex(ValueError, message):
                        prepare_mkdocs.per_file_problem_metadata(directory)

    def test_manifest_rejects_unknown_source_stem(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = self.make_directory(
                temporary_directory,
                """missing:
  title: Missing Source
  difficulty: easy
  topics: arithmetic
  patterns: direct-formula
  techniques: []
""",
            )

            with self.assertRaisesRegex(ValueError, "unknown source stem: missing"):
                prepare_mkdocs.per_file_problem_metadata(directory)

    def test_directory_problem_note_takes_precedence_over_manifest(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            materials = root / "materials"
            destination = root / "destination"
            directory = materials / "Collection" / "sample"
            directory.mkdir(parents=True)
            (directory / "sample.py").write_text("print(1)\n", encoding="utf-8")
            (directory / "problem.md").write_text(
                """---
title: Directory Title
difficulty: easy
topics: arithmetic
patterns: direct-formula
techniques: []
---
Directory notes.
""",
                encoding="utf-8",
            )
            (directory / "_problems.yml").write_text(
                "- deliberately malformed and ignored\n", encoding="utf-8"
            )

            with patch.object(prepare_mkdocs, "MATERIALS", materials), patch.object(
                prepare_mkdocs, "DESTINATION", destination
            ):
                prepare_mkdocs.write_program_catalog()

            catalog = (destination / "programs" / "index.md").read_text(encoding="utf-8")
            self.assertIn("Directory Title", catalog)
            self.assertIn('data-program-difficulty="easy"', catalog)

    def test_catalog_uses_per_file_title_difficulty_and_tags(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            materials = root / "materials"
            destination = root / "destination"
            directory = materials / "Loose" / "chapter"
            directory.mkdir(parents=True)
            (directory / "search.cpp").write_text("int main() {}\n", encoding="utf-8")
            (directory / "search.py").write_text("print('done')\n", encoding="utf-8")
            (directory / "_problems.yml").write_text(
                """search:
  title: Curated Search
  difficulty: hard
  topics: [array]
  patterns: [first-true]
  techniques: [lower-bound]
""",
                encoding="utf-8",
            )

            with patch.object(prepare_mkdocs, "MATERIALS", materials), patch.object(
                prepare_mkdocs, "DESTINATION", destination
            ):
                prepare_mkdocs.write_program_catalog()

            catalog = (destination / "programs" / "index.md").read_text(encoding="utf-8")
            self.assertEqual(catalog.count("<strong>Curated Search</strong>"), 1)
            self.assertIn('data-program-difficulty="hard"', catalog)
            self.assertIn('data-program-tags="array"', catalog)
            self.assertIn('first-true', catalog)
            self.assertIn('lower bound', catalog)
            self.assertIn('data-program-tag="array"', catalog)
            self.assertNotIn('data-program-tag="first-true"', catalog)
            self.assertNotIn('data-program-tag="lower-bound"', catalog)
            self.assertNotIn("input-output", catalog)
            self.assertIn("C++ / Python", catalog)
            self.assertIn('<table class="program-table">', catalog)
            self.assertIn('data-program-sort="title"', catalog)
            self.assertIn('data-program-language="C++ / Python"', catalog)

    def test_catalog_keeps_different_stems_with_the_same_curated_title_separate(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            materials = root / "materials"
            destination = root / "destination"
            directory = materials / "Loose" / "chapter"
            directory.mkdir(parents=True)
            (directory / "first.py").write_text("print('first')\n", encoding="utf-8")
            (directory / "second.py").write_text("print('second')\n", encoding="utf-8")
            (directory / "_problems.yml").write_text(
                """first:
  title: Shared Display Title
  difficulty: easy
  topics: [arithmetic]
  patterns: [direct-formula]
  techniques: []
second:
  title: Shared Display Title
  difficulty: hard
  topics: [array]
  patterns: [quotient-remainder]
  techniques: []
""",
                encoding="utf-8",
            )

            with patch.object(prepare_mkdocs, "MATERIALS", materials), patch.object(
                prepare_mkdocs, "DESTINATION", destination
            ):
                prepare_mkdocs.write_program_catalog()

            catalog = (destination / "programs" / "index.md").read_text(encoding="utf-8")
            self.assertEqual(catalog.count("<strong>Shared Display Title</strong>"), 2)
            self.assertIn("#source-first-py", catalog)
            self.assertIn("#source-second-py", catalog)

    def test_catalog_indexes_source_without_curated_metadata(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            materials = root / "materials"
            destination = root / "destination"
            directory = materials / "Loose" / "chapter"
            directory.mkdir(parents=True)
            (directory / "orphan.py").write_text("print('orphan')\n", encoding="utf-8")

            with patch.object(prepare_mkdocs, "MATERIALS", materials), patch.object(
                prepare_mkdocs, "DESTINATION", destination
            ):
                prepare_mkdocs.write_program_catalog()

            catalog = (destination / "programs" / "index.md").read_text(encoding="utf-8")
            self.assertIn('href="../Loose/chapter/#source-orphan-py"', catalog)
            self.assertIn('data-program-title="orphan"', catalog)
            self.assertIn('data-program-difficulty="unrated" data-program-tags=""', catalog)
            self.assertIn("chapter orphan.py", catalog)


class RepositoryCatalogCoverageTests(unittest.TestCase):
    def test_repository_catalog_uses_only_curated_tags(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            destination = Path(temporary_directory) / "destination"
            with patch.object(prepare_mkdocs, "DESTINATION", destination):
                prepare_mkdocs.write_program_catalog()

            catalog = (destination / "programs" / "index.md").read_text(encoding="utf-8")
            # The 28 legacy Snakify solutions are no longer published.
            self.assertGreaterEqual(catalog.count('class="source-card program-row"'), 75)
            self.assertNotIn("../snakify/ch1/", catalog)
            self.assertNotIn("../snakify/ch2/", catalog)
            for reading_signal in (
                "input-output",
                "loop",
                "condition",
                "array-list",
                "stack-queue",
            ):
                self.assertNotIn(f'data-program-tag="{reading_signal}"', catalog)
                self.assertNotIn(f'data-program-tags="{reading_signal}"', catalog)


class SourcePageMetadataTests(unittest.TestCase):
    def make_page(self, root, files, manifest=None, note=None):
        materials = root / "materials"
        destination = root / "destination"
        directory = materials / "TQC" / "chapter"
        directory.mkdir(parents=True)
        for name, contents in files.items():
            (directory / name).write_text(contents, encoding="utf-8")
            copied = destination / "TQC" / "chapter" / name
            copied.parent.mkdir(parents=True, exist_ok=True)
            copied.write_text(contents, encoding="utf-8")
        if manifest is not None:
            (directory / "_problems.yml").write_text(manifest, encoding="utf-8")
        if note is not None:
            (directory / "problem.md").write_text(note, encoding="utf-8")

        with patch.object(prepare_mkdocs, "MATERIALS", materials), patch.object(
            prepare_mkdocs, "DESTINATION", destination
        ):
            prepare_mkdocs.write_source_index("TQC")
        return (destination / "TQC" / "chapter" / "index.md").read_text(encoding="utf-8")

    def test_tqc_files_use_their_own_titles_and_tags(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            page = self.make_page(
                Path(temporary_directory),
                {"101.py": "print(1)\n", "102.py": "print(2)\n"},
                manifest="""101:
  title: First Exercise
  difficulty: easy
  topics: [arithmetic]
  patterns: [direct-formula]
  techniques: []
102:
  title: Second Exercise
  difficulty: medium
  topics: [string, output-formatting]
  patterns: [fixed-width-formatting]
  techniques: [alignment-formatting]
""",
            )

        first, second = page.split('<a id="source-102-py"></a>')
        self.assertIn('<a id="source-101-py"></a>', first)
        self.assertIn("## `101.py` — First Exercise", first)
        self.assertIn("First Exercise 的一份可執行解法", first)
        self.assertIn(">arithmetic</span>", first)
        self.assertIn(">direct-formula</span>", first)
        self.assertNotIn(">string</span>", first)
        self.assertIn("[開啟原始檔](101.py){ .source-download }", first)
        self.assertIn("## `102.py` — Second Exercise", second)
        self.assertIn("Second Exercise 的一份可執行解法", second)
        self.assertIn(">string</span>", second)
        self.assertIn(">fixed-width-formatting</span>", second)
        self.assertIn(">alignment-formatting</span>", second)
        self.assertNotIn(">arithmetic</span>", second)
        self.assertIn("[開啟原始檔](102.py){ .source-download }", second)

    def test_directory_note_takes_precedence_over_manifest_on_source_page(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            page = self.make_page(
                Path(temporary_directory),
                {"101.py": "print(1)\n"},
                manifest="- invalid manifest that must be ignored\n",
                note="""---
title: Directory Exercise
difficulty: easy
topics: [array]
patterns: [direct-formula]
techniques: []
---
Directory notes.
""",
            )

        self.assertIn("# Directory Exercise", page)
        self.assertIn("Directory notes.", page)
        self.assertIn("## `101.py`\n\n", page)
        self.assertIn("Directory Exercise 的一份可執行解法", page)
        self.assertIn(">array</span>", page)
        self.assertIn(">direct-formula</span>", page)
        self.assertIn('<a id="source-101-py"></a>', page)
        self.assertIn("[開啟原始檔](101.py){ .source-download }", page)

    def test_only_annotated_files_get_reading_guides(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            page = self.make_page(
                Path(temporary_directory),
                {"101.py": "print(1)\n", "102.cpp": "#include <iostream>\nint main() {}\n"},
                manifest="101: {title: First, topics: [array], difficulty: easy, patterns: [direct-formula], techniques: []}\n",
            )
        first, second = page.split('<a id="source-102-cpp"></a>')
        self.assertIn('class="code-explanation"', first)
        self.assertNotIn('class="code-explanation"', second)
        self.assertIn("[開啟原始檔](102.cpp)", second)

    def test_directory_without_manifest_places_code_in_solution_section(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            page = self.make_page(
                Path(temporary_directory), {"101.py": "print(1)\n"}
            )
            self.assertEqual(
                page,
                "# chapter\n\n"
                "[← 回到程式索引](../index.md)\n\n"
                '<a id="solution"></a>\n\n'
                "## 解答程式\n\n"
                '<a id="source-101-py"></a>\n\n'
                "### `101.py`\n\n"
                "[開啟原始檔](101.py){ .source-download }\n\n"
                "````python\nprint(1)\n````\n\n",
            )


class MainSmokeTests(unittest.TestCase):
    def test_main_builds_an_isolated_documentation_tree(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_root = Path(temporary_directory)
            root = temporary_root / "fixture-project"
            destination = temporary_root / "generated-docs"
            generated_config = temporary_root / "generated-mkdocs.yml"
            materials = root / "materials"

            (root / "website" / "assets").mkdir(parents=True)
            (root / "website" / "assets" / "fixture.txt").write_text(
                "website asset\n", encoding="utf-8"
            )
            (root / "README.md").write_text("# Fixture Home\n", encoding="utf-8")
            (root / "mkdocs.yml").write_text(
                "site_name: Fixture\ndocs_dir: .mkdocs-docs\nnav:\n  - Old: old.md\n",
                encoding="utf-8",
            )

            for chapter in ("ch1", "ch2"):
                legacy = materials / "snakify" / chapter
                legacy.mkdir(parents=True)
                (legacy / "legacy.cpp").write_text("int main() {}", encoding="utf-8")
                (legacy.parent / f"{chapter}_ch.md").write_text(f"# Lesson {chapter}", encoding="utf-8")

            atcoder = materials / "AtCoder" / "abc123_a"
            atcoder.mkdir(parents=True)
            (atcoder / "solution.cpp").write_text("int main() {}\n", encoding="utf-8")
            for contest, letter in [("ABC488", "A"), ("ABC488", "B"), ("ABC489", "A")]:
                problem = materials / "AtCoder" / contest / letter
                problem.mkdir(parents=True)
                (problem / "AB.py").write_text("print(1)\n", encoding="utf-8")
            (materials / "ZeroJudge").mkdir()

            lesson_directory = materials / "Lessons"
            lesson_directory.mkdir(parents=True)
            (lesson_directory / "intro.md").write_text(
                "# Fixture Introduction\n\nWelcome.\n", encoding="utf-8"
            )

            problem_directory = materials / "Problems" / "sample"
            problem_directory.mkdir(parents=True)
            (problem_directory / "problem.md").write_text(
                """---
title: Fixture Challenge
difficulty: easy
topics: arithmetic
patterns: direct-formula
techniques: []
---
## Approach

Repeat once per input.
""",
                encoding="utf-8",
            )
            (problem_directory / "solution.py").write_text(
                "for value in range(3):\n    print(value)\n", encoding="utf-8"
            )

            for chapter, slug, title, order in (
                ("Introductory_Problems", "intro", "Intro Problem", 1),
                ("Sorting_and_Searching", "sorting", "Sorting Problem", 101),
            ):
                cses_directory = materials / "CSES_problem_set" / chapter / slug
                cses_directory.mkdir(parents=True)
                (cses_directory / "problem.md").write_text(
                    f"""---
title: {title}
difficulty: easy
order: {order}
topics: [arithmetic]
patterns: []
techniques: []
---
""",
                    encoding="utf-8",
                )
                (cses_directory / "solution.cpp").write_text(
                    "int main() {}\n", encoding="utf-8"
                )

            with ExitStack() as patches:
                patches.enter_context(patch.object(prepare_mkdocs, "ROOT", root))
                patches.enter_context(patch.object(prepare_mkdocs, "DESTINATION", destination))
                patches.enter_context(
                    patch.object(prepare_mkdocs, "GENERATED_CONFIG", generated_config)
                )
                patches.enter_context(patch.object(prepare_mkdocs, "MATERIALS", materials))
                prepare_mkdocs.main()

            self.assertEqual(
                (destination / "index.md").read_text(encoding="utf-8"),
                "# Fixture Home\n",
            )
            lesson_index = (destination / "Lessons" / "index.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("# Lessons 教材索引", lesson_index)
            self.assertIn("Fixture Introduction", lesson_index)

            program_index = (destination / "programs" / "index.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("# 程式標籤搜尋", program_index)
            self.assertIn("Fixture Challenge", program_index)
            self.assertIn("abc123_a solution.cpp", program_index)
            self.assertIn('../AtCoder/abc123_a/#source-solution-cpp', program_index)
            self.assertIn("目前還沒有收錄題目", (destination / "ZeroJudge/index.md").read_text())
            contest_root = destination / "AtCoder"
            overview = (contest_root / "index.md").read_text()
            self.assertIn('href="ABC488/"', overview)
            self.assertIn('href="ABC489/"', overview)
            self.assertNotIn('href="ABC488/A/"', overview)
            contest_page = (contest_root / "ABC488/index.md").read_text()
            self.assertLess(contest_page.index("## A"), contest_page.index("## B"))
            self.assertEqual(contest_page.count("print(1)"), 2)
            for letter in ("A", "B"):
                anchor = f"source-{letter.lower()}-ab-py"
                self.assertIn(f'<a id="{anchor}">', contest_page)
                self.assertIn(f"../AtCoder/ABC488/#{anchor}", program_index)
                self.assertIn(f"[開啟原始檔]({letter}/AB.py)", contest_page)
                self.assertFalse((contest_root / "ABC488" / letter / "index.md").exists())
            self.assertNotIn("## B", (contest_root / "ABC489/index.md").read_text())
            self.assertIn('"ABC488": "AtCoder/ABC488/index.md"', generated_config.read_text())
            self.assertNotIn("AtCoder/ABC488/A/index.md", generated_config.read_text())
            self.assertIn('href="abc123_a/"', (destination / "AtCoder/index.md").read_text())
            self.assertIn("int main() {}", (destination / "AtCoder/abc123_a/index.md").read_text())
            self.assertIn('"abc123_a": "AtCoder/abc123_a/index.md"', generated_config.read_text())

            problem_page = (destination / "Problems" / "sample" / "index.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("# Fixture Challenge", problem_page)
            self.assertIn("## 題目與解析", problem_page)
            self.assertIn("## 解答程式", problem_page)
            self.assertIn("Repeat once per input.", problem_page)
            self.assertIn("for value in range(3):", problem_page)

            config = generated_config.read_text(encoding="utf-8")
            navigation = prepare_mkdocs.yaml.safe_load("nav:" + config.split("\nnav:", 1)[1])["nav"]
            self.assertEqual(
                [next(iter(entry)) for entry in navigation],
                ["首頁", "C++ 學習路線", "程式標籤搜尋", "學習教材", "練習與題解", "解答專區", "其他工具"],
            )
            courses = navigation[3]["學習教材"]
            practice = navigation[4]["練習與題解"]
            self.assertTrue(any("Lessons" in section for section in courses))
            for chapter in ("ch1", "ch2"):
                self.assertFalse((destination / "snakify" / chapter).exists())
                self.assertNotIn(f"snakify/{chapter}/", config)
                self.assertIn(f"snakify/{chapter}_ch.md", config)
                self.assertIn(f"{chapter}_ch/", (destination / "snakify/index.md").read_text())
            self.assertTrue(any("Problems" in section for section in practice))
            for section in courses + practice:
                pages = next(iter(section.values()))
                self.assertTrue(next(iter(pages[0].values())).endswith("/index.md"))
            self.assertIn('  - "首頁": "index.md"', config)
            self.assertIn('  - "程式標籤搜尋": "programs/index.md"', config)
            self.assertIn('"Fixture Challenge": "Problems/sample/index.md"', config)
            self.assertIn('      - "Introductory Problems":', config)
            self.assertIn(
                '          - "Intro Problem": "CSES_problem_set/Introductory_Problems/intro/index.md"',
                config,
            )
            self.assertIn('      - "Sorting and Searching":', config)
            self.assertIn(
                '          - "Sorting Problem": "CSES_problem_set/Sorting_and_Searching/sorting/index.md"',
                config,
            )
            self.assertNotIn("intro.md</span>", lesson_index)
            self.assertTrue((destination / "assets" / "fixture.txt").is_file())


if __name__ == "__main__":
    unittest.main()
