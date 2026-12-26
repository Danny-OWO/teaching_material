"""Prepare an isolated MkDocs source tree without editing teaching materials."""

from pathlib import Path
import html
import json
import re
import shutil
from urllib.parse import quote

import yaml


ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / ".mkdocs-docs"
GENERATED_CONFIG = ROOT / ".mkdocs.generated.yml"
MATERIALS = ROOT / "materials"
PUBLISHED_SUFFIXES = {
    ".md", ".txt", ".jpg", ".jpeg", ".png", ".gif", ".svg",
    ".cpp", ".py", ".ipynb", ".pdf",
}
IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".gif", ".svg"}
SOURCE_SUFFIXES = {".cpp", ".py"}
JUDGE_DIRECTORIES = {"AtCoder", "ZeroJudge"}
DISPLAY_NAMES = {
    "AtCoder": "AtCoder 題解",
    "APCS": "APCS 課程",
    "Butterfly flying practice": "BFP（Butterfly Flying Practice）",
    "codecat": "CodeCat",
    "CSES_problem_set": "CSES Problem Set",
    "ITS Python": "ITS Python 考試教材",
    "leetcode": "LeetCode",
    "snakify": "Snakify C++",
    "TQC python": "TQC Python",
    "ZeroJudge": "ZeroJudge 題解",
}

# The physical CSES directory hierarchy is the source of truth for chapters.
CSES_CHAPTERS = (
    ("Introductory_Problems", "Introductory Problems"),
    ("Sorting_and_Searching", "Sorting and Searching"),
)

DIFFICULTY_LABELS = {
    "easy": "簡單",
    "medium": "中等",
    "hard": "困難",
}

DIFFICULTY_ORDER = {"easy": 1, "medium": 2, "hard": 3}

LANGUAGE_NAMES = {".cpp": "C++", ".py": "Python"}

TAG_FIELDS = ("topics", "patterns", "techniques")
TAG_LIMITS = {"topics": (1, 3), "patterns": (0, 2), "techniques": (0, 2)}
TAG_TAXONOMY_PATH = Path(__file__).with_name("tag_taxonomy.yml")


def load_tag_taxonomy(path: Path = TAG_TAXONOMY_PATH) -> tuple[dict[str, str], dict[str, list[str]], dict[str, str]]:
    """Load canonical tags, search aliases, and reverse alias suggestions."""
    taxonomy = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if set(taxonomy) != set(TAG_FIELDS):
        raise ValueError(f"{path} must define exactly: {', '.join(TAG_FIELDS)}")
    tag_fields: dict[str, str] = {}
    tag_aliases: dict[str, list[str]] = {}
    alias_targets: dict[str, str] = {}
    for field in TAG_FIELDS:
        entries = taxonomy[field]
        if not isinstance(entries, dict):
            raise ValueError(f"{field} in {path} must be a mapping")
        for tag, aliases in entries.items():
            if tag in tag_fields:
                raise ValueError(f"Duplicate canonical tag in {path}: {tag}")
            if not isinstance(tag, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", tag):
                raise ValueError(f"Invalid canonical tag in {path}: {tag!r}")
            if not isinstance(aliases, list) or not all(isinstance(alias, str) for alias in aliases):
                raise ValueError(f"Aliases for {tag} in {path} must be a list of strings")
            tag_fields[tag] = field
            generated_aliases = [tag.replace("-", " "), tag.replace("-", "_")]
            tag_aliases[tag] = list(dict.fromkeys([*generated_aliases, *aliases]))
            for alias in tag_aliases[tag]:
                normalized_alias = alias.casefold()
                existing = alias_targets.get(normalized_alias)
                if existing and existing != tag:
                    raise ValueError(f"Alias {alias!r} maps to both {existing} and {tag}")
                alias_targets[normalized_alias] = tag
    for alias, target in alias_targets.items():
        if alias in tag_fields and alias != target:
            raise ValueError(f"Alias {alias!r} for {target} conflicts with a canonical tag")
    return tag_fields, tag_aliases, alias_targets


TAG_FIELD_BY_SLUG, TAG_ALIASES, TAG_ALIAS_TARGETS = load_tag_taxonomy()

# These lexical signals explain how to read a source file. Catalogue topics are
# intentionally separate and must come from validated, curated metadata.
CODE_SIGNALS = [
    ("input-output", "輸入輸出", r"\b(?:cin|cout|input|print)\b", "從標準輸入取得資料，並把答案寫到標準輸出。"),
    ("loop", "迴圈", r"\b(?:for|while)\s*\(?", "使用迴圈重複處理資料；閱讀時要特別確認邊界與終止條件。"),
    ("condition", "條件判斷", r"\bif\s*\(?", "用條件分支處理不同情況，分支條件就是這份程式的決策核心。"),
    ("recursion", "遞迴", r"\b(?:dfs|recur\w*)\s*\(", "包含遞迴呼叫；請先找 base case，再追蹤每次呼叫如何縮小問題。"),
    ("sorting", "排序", r"\b(?:sort\s*\(|sorted\s*\(|\.sort\s*\()", "先排序資料，通常是為了建立單調性或讓後續搜尋更容易。"),
    ("binary-search", "二分搜尋", r"\b(?:lower_bound|upper_bound|binary_search|bisect)\b", "利用已排序資料做二分搜尋，把線性查找縮短為對數級。"),
    ("prefix-sum", "前綴和", r"\b(?:prefix|prefix_sum|presum|pre_sum)\b", "預先累積前綴資訊，換取之後更快的區間或查詢計算。"),
    ("dynamic-programming", "動態規劃", r"\b(?:dp|memo)\s*[\[=]", "保存子問題答案以避免重複計算；狀態定義與轉移式應一起閱讀。"),
    ("array-list", "陣列／串列", r"\b(?:vector\s*<|list\s*\(|\w+\s*\[[^\]]+\])", "以陣列或串列保存一組資料，索引範圍是最常見的出錯點。"),
    ("map-dictionary", "映射表", r"\b(?:map\s*<|unordered_map\s*<|dict\s*\(|defaultdict)\b", "用 key 對應 value，適合計數、查表或記錄狀態。"),
    ("set", "集合", r"\b(?:set\s*<|unordered_set\s*<|set\s*\()", "用集合維護不重複元素或加速成員查詢。"),
    ("stack-queue", "堆疊／佇列", r"\b(?:stack|queue|deque)\s*[<(]", "使用堆疊或佇列控制資料的處理順序。"),
    ("string", "字串", r"\b(?:string\s+|str\s*\(|getline\s*\()", "包含字串處理；留意空白、換行與索引切片的邊界。"),
    ("formatting", "格式化輸出", r"(?:setprecision|setw|\{:[^}]+\}|\.format\s*\(|f['\"])", "輸出格式是答案的一部分，寬度、對齊與小數位數都不能靠感覺。"),
]


def material_directories() -> list[Path]:
    """Return every non-hidden top-level material directory."""
    return sorted(
        (path for path in MATERIALS.iterdir() if path.is_dir() and not path.name.startswith(".")),
        key=lambda path: path.name.lower(),
    )


def display_name(directory_name: str) -> str:
    return DISPLAY_NAMES.get(directory_name, directory_name.replace("_", " "))


def natural_sort_key(value: str | Path) -> tuple:
    """Sort embedded numbers numerically, so chapter 10 follows chapter 9."""
    return tuple(
        int(part) if part.isdigit() else part.casefold()
        for part in re.split(r"(\d+)", str(value))
    )


def normalize_markdown_tables(path: Path) -> None:
    """Normalize Docsify-tolerated Markdown syntax in the isolated build copy."""
    text = path.read_text(encoding="utf-8")
    text = text.replace(
        '<div style="font-size: 18px; line-height: 2;">',
        '<div markdown="1" class="problem-list">',
    )
    text = text.replace('src="./resources\\', 'src="../resources/')
    text = text.replace('src="./resources/', 'src="../resources/')
    text = re.sub(
        r"(?<!\$)\$\$[ \t]*(.+?)[ \t]*\$\$(?!\$)",
        r"$\1$",
        text,
    )
    text = re.sub(r"(?m)^[*+-]\s+(\d+[.)]\s+)", r"\1", text)
    lines = text.splitlines(keepends=True)
    normalized: list[str] = []
    inside_display_math = False
    inside_code_fence = False

    for index, line in enumerate(lines):
        stripped = line.strip()
        next_line = lines[index + 1] if index + 1 < len(lines) else ""
        if stripped.startswith("```") or stripped.startswith("~~~"):
            normalized.append(line)
            inside_code_fence = not inside_code_fence
            continue

        if not inside_code_fence and stripped == "$$":
            if not inside_display_math and normalized and normalized[-1].strip():
                normalized.append("\n")
            normalized.append(line)
            inside_display_math = not inside_display_math
            if not inside_display_math and next_line.strip():
                normalized.append("\n")
            continue

        is_top_level_list = bool(re.match(r"^(?:[*+-]|\d+[.)])\s+", line))
        next_is_top_level_list = bool(re.match(r"^(?:[*+-]|\d+[.)])\s+", next_line))
        if not inside_code_fence and is_top_level_list:
            previous_line = lines[index - 1] if index > 0 else ""
            previous_is_top_level_list = bool(
                re.match(r"^(?:[*+-]|\d+[.)])\s+", previous_line)
            )
            if normalized and normalized[-1].strip() and not previous_is_top_level_list:
                normalized.append("\n")
            normalized.append(line)
            if next_line.strip() and not next_is_top_level_list:
                normalized.append("\n")
            continue

        is_table_header = line.lstrip().startswith("|") and next_line.lstrip().startswith("| :---")
        if is_table_header and normalized and normalized[-1].strip():
            normalized.append("\n")
        normalized.append(line)

    path.write_text("".join(normalized), encoding="utf-8")


def published_paths(root: Path, pattern: str = "*"):
    """Keep legacy Snakify solutions out of downloads, navigation and search."""
    for path in root.rglob(pattern):
        if root == MATERIALS / "snakify" and path.relative_to(root).parts[0] in {"ch1", "ch2"}:
            continue
        yield path


def copy_published_files(source: Path, destination: Path) -> None:
    for path in published_paths(source):
        if not path.is_file() or path.suffix.lower() not in PUBLISHED_SUFFIXES:
            continue
        if path.name == "problem.md":
            # Sidecar content is merged into the generated problem page below.
            continue
        target = destination / path.relative_to(source)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
        if target.suffix.lower() == ".md":
            normalize_markdown_tables(target)


def source_page_title(path: Path, base: Path) -> str:
    relative = path.relative_to(base)
    return relative.parent.as_posix() if relative.parent != Path(".") else path.stem


def markdown_title(path: Path) -> str:
    text = path.read_text(encoding="utf-8", errors="replace")
    heading = re.search(r"(?m)^#\s+(.+?)\s*$", text)
    return heading.group(1) if heading else path.stem


def read_frontmatter(path: Path) -> tuple[dict, str]:
    """Read optional YAML frontmatter and return it separately from Markdown."""
    text = path.read_text(encoding="utf-8", errors="replace")
    match = re.match(r"\A---\s*\n(.*?)\n---\s*\n?", text, flags=re.DOTALL)
    if not match:
        return {}, text
    metadata = yaml.safe_load(match.group(1)) or {}
    if not isinstance(metadata, dict):
        raise ValueError(f"Frontmatter in {path} must be a mapping")
    return metadata, text[match.end():]


def normalize_problem_metadata(metadata: dict, source: Path) -> dict:
    """Validate and normalize metadata shared by problem notes and manifests."""
    required = {"title", "difficulty", *TAG_FIELDS}
    missing = sorted(required - metadata.keys())
    if missing:
        raise ValueError(f"{source} is missing required metadata: {', '.join(missing)}")
    difficulty = str(metadata["difficulty"]).lower()
    if difficulty not in {*DIFFICULTY_LABELS, "unrated"}:
        raise ValueError(f"{source} has invalid difficulty: {difficulty}")
    normalized = dict(metadata)
    normalized["difficulty"] = difficulty
    for key in (*TAG_FIELDS, "prerequisites", "pitfalls"):
        value = normalized.get(key, [])
        normalized[key] = value if isinstance(value, list) else [value]
    for field in TAG_FIELDS:
        values = normalized[field]
        if not all(isinstance(value, str) and value for value in values):
            raise ValueError(f"{field} in {source} must contain non-empty strings")
        if len(values) != len(set(values)):
            raise ValueError(f"{field} in {source} contains duplicate tags")
        minimum, maximum = TAG_LIMITS[field]
        if not minimum <= len(values) <= maximum:
            raise ValueError(
                f"{field} in {source} must contain between {minimum} and {maximum} tags"
            )
        for tag in values:
            actual_field = TAG_FIELD_BY_SLUG.get(tag)
            if actual_field == field:
                continue
            alias_target = TAG_ALIAS_TARGETS.get(tag.casefold())
            if alias_target:
                raise ValueError(
                    f"{tag!r} in {source} is an alias; use canonical tag {alias_target!r}"
                )
            if actual_field:
                raise ValueError(
                    f"{tag!r} in {source} belongs in {actual_field}, not {field}"
                )
            raise ValueError(f"Unknown {field} tag in {source}: {tag!r}")
    return normalized


def problem_metadata(directory: Path) -> tuple[dict, str] | None:
    note = directory / "problem.md"
    if not note.exists():
        return None
    metadata, body = read_frontmatter(note)
    return normalize_problem_metadata(metadata, note), body


def per_file_problem_metadata(directory: Path) -> dict[str, dict]:
    """Read metadata keyed by source stem for a loose exercise directory."""
    manifest = directory / "_problems.yml"
    if not manifest.exists():
        return {}
    entries = yaml.safe_load(manifest.read_text(encoding="utf-8"))
    if entries is None:
        entries = {}
    if not isinstance(entries, dict):
        raise ValueError(f"Manifest in {manifest} must be a mapping")

    source_stems = {
        path.stem
        for path in directory.iterdir()
        if path.is_file() and path.suffix.lower() in SOURCE_SUFFIXES
    }
    normalized_entries: dict[str, dict] = {}
    for manifest_key, metadata in entries.items():
        if isinstance(manifest_key, bool) or not isinstance(manifest_key, (str, int)):
            raise ValueError(
                f"Manifest key {manifest_key!r} in {manifest} must be a string or integer"
            )
        stem = str(manifest_key)
        if stem in normalized_entries:
            raise ValueError(
                f"{manifest} has duplicate source stem after key normalization: {stem}"
            )
        if not isinstance(metadata, dict):
            raise ValueError(f"Entry {manifest_key!r} in {manifest} must be a mapping")
        if stem not in source_stems:
            raise ValueError(f"{manifest} references unknown source stem: {stem}")
        normalized_entries[stem] = normalize_problem_metadata(metadata, manifest)
    return normalized_entries


def badges(values: list[str], css_class: str = "problem-tag") -> str:
    return "".join(
        f'<span class="{css_class} tag-tone-{sum(map(ord, str(value).lower())) % 6}">'
        f'{html.escape(str(value))}</span>'
        for value in values
    )


def searchable_tag_terms(values: list[str]) -> list[str]:
    """Expand canonical metadata tags with non-display search aliases."""
    return list(
        dict.fromkeys(
            term
            for tag in values
            for term in (tag, *TAG_ALIASES.get(tag, []))
        )
    )


def source_anchor(path: Path, *, contest: bool = False) -> str:
    """Return a stable HTML anchor for a source file."""
    name = f"{path.parent.name}-{path.name}" if contest else path.name
    return "source-" + re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def inferred_code_notes(path: Path) -> tuple[list[str], list[str]]:
    """Infer reading signals from syntax without creating catalogue metadata."""
    text = path.read_text(encoding="utf-8", errors="replace")
    signals = [LANGUAGE_NAMES[path.suffix.lower()]]
    notes: list[str] = []
    for slug, label, pattern, explanation in CODE_SIGNALS:
        if re.search(pattern, text, flags=re.IGNORECASE):
            signals.append(slug)
            notes.append(explanation)

    # Detect direct self-recursion without mistaking `return helper(...)` for a
    # recursive call.  A declared function name must occur again in its body.
    function_names = (
        re.findall(r"(?m)^\s*def\s+([A-Za-z_]\w*)\s*\(", text)
        if path.suffix.lower() == ".py"
        else re.findall(r"(?m)^\s*(?:[\w:<>,*&]+\s+)+([A-Za-z_]\w*)\s*\([^;]*\)\s*\{", text)
    )
    if any(len(re.findall(rf"\b{re.escape(name)}\s*\(", text)) > 1 for name in function_names):
        if "recursion" not in signals:
            signals.append("recursion")
            notes.append("包含遞迴呼叫；請先找 base case，再追蹤每次呼叫如何縮小問題。")

    if path.suffix.lower() == ".cpp" and "#include <bits/stdc++.h>" in text:
        notes.append("`bits/stdc++.h` 在競賽環境很方便，但不是標準 C++ 標頭；正式專案應改引入實際使用的標頭。")
    if not notes:
        notes.append("程式採直線式流程完成計算；依序追蹤變數從輸入、轉換到輸出即可掌握它。")

    # Preserve discovery order while removing signals matched by multiple rules.
    unique_signals = list(dict.fromkeys(signal for signal in signals if signal))
    return unique_signals, list(dict.fromkeys(notes))


def source_explanation(path: Path, group_title: str, metadata: dict, lesson_body: str = "") -> str:
    # Syntax alone is insufficient to show a reading guide.
    if not lesson_body.strip() and not any(metadata.get(field) for field in TAG_FIELDS):
        return ""
    signals, notes = inferred_code_notes(path)
    language = LANGUAGE_NAMES[path.suffix.lower()]
    signal_markup = badges(signals, "code-tag code-tag--signal")
    metadata_rows = "".join(
        (
            f'  <div class="code-explanation__metadata-row"><b>{field.title()}</b>'
            f'<span>{badges(metadata.get(field, []), f"code-tag code-tag--{field}")}</span></div>\n'
        )
        for field in TAG_FIELDS
        if metadata.get(field)
    )
    metadata_markup = (
        f'  <div class="code-explanation__metadata">\n{metadata_rows}  </div>\n'
        if metadata_rows
        else ""
    )
    note_markup = "".join(f"    <li>{item}</li>\n" for item in notes)
    return (
        '<div class="code-explanation" markdown="1">\n'
        '  <div class="code-explanation__heading">\n'
        f'    <strong>怎麼讀這份 {language} 程式</strong>\n'
        f'    <span>{html.escape(group_title)} 的一份可執行解法</span>\n'
        '  </div>\n'
        f'{metadata_markup}'
        f'  <div class="code-explanation__signals"><b>Reading signals</b><span>{signal_markup}</span></div>\n'
        '  <ul>\n'
        f'{note_markup}'
        '  </ul>\n'
        '</div>\n\n'
    )


def problem_summary(metadata: dict) -> str:
    source = str(metadata.get("source", ""))
    problem_id = str(metadata.get("problemId", ""))
    return " · ".join(part for part in (source, problem_id) if part)


def source_directory_sort_key(directory: Path, source_root: Path) -> tuple:
    note = problem_metadata(directory)
    order = int(note[0].get("order", 999)) if note else 999
    return (order, directory.relative_to(source_root).as_posix().lower())


def cses_chapter(directory: Path, source_root: Path) -> str:
    """Read a CSES problem's chapter from its physical parent directory."""
    relative = directory.relative_to(source_root)
    if len(relative.parts) < 2:
        return "其他題目"
    chapter_directory = relative.parts[0]
    for directory_name, title in CSES_CHAPTERS:
        if chapter_directory == directory_name:
            return title
    return "其他題目"


def atcoder_contests(root: Path, directories: list[Path]) -> dict[Path, list[Path]]:
    contests: dict[Path, list[Path]] = {}
    for directory in sorted(directories, key=lambda path: natural_sort_key(path.relative_to(root).as_posix())):
        # Keep legacy single-folder solutions accessible without overwriting their pages.
        if directory.parent.parent == root and directory.parent not in directories:
            contests.setdefault(directory.parent, []).append(directory)
    return contests


def atcoder_overview(
    root: Path, groups: dict[Path, list[Path]], contests: dict[Path, list[Path]]
) -> list[str]:
    overview = [
        "# AtCoder 題解\n\n選擇比賽，即可在同一頁查看各題的解答程式。\n\n",
        '<label class="source-search"><span>搜尋比賽或程式檔</span>'
        '<input type="search" placeholder="ABC488、AB.py" autocomplete="off"></label>\n\n',
        '<div class="source-index">\n',
    ]

    def card(target: str, title: str, details: str, search: str) -> str:
        return (
            f'  <a class="source-card" href="{quote(target)}/" data-source-search="{html.escape(search.lower())}">'
            f'<strong>{html.escape(title)}</strong><span>{html.escape(details)}</span></a>\n'
        )

    for contest, problems in contests.items():
        search = [contest.name]
        for problem in problems:
            filenames = " · ".join(file.name for file in groups[problem])
            search.append(f"{contest.name} {problem.name} {filenames}")
        overview.append(card(contest.name, contest.name, " · ".join(p.name for p in problems), " ".join(search)))

    for directory, files in groups.items():
        if directory.parent in contests:
            continue
        target = directory.relative_to(root).as_posix() if directory != root else "_root"
        filenames = " · ".join(file.name for file in files)
        overview.append(card(target, target, filenames, f"{target} {filenames}"))
    overview.append("</div>\n\n")
    return overview


def source_overview(
    source_root: Path, display_name: str, markdown_files: list[Path],
    groups: dict[Path, list[Path]], problem_notes: dict[Path, tuple[dict, str]],
) -> list[str]:
    directory_name = source_root.name
    has_problem_notes = bool(problem_notes)
    available_topics = sorted(
        {
            str(topic)
            for metadata, _ in problem_notes.values()
            for topic in metadata["topics"]
        },
        key=str.lower,
    )

    # Keep the Snakify overview focused on lessons.
    lessons_only = directory_name == "snakify"
    index_kind = "題庫" if has_problem_notes else ("教材與程式" if markdown_files else "程式")
    if lessons_only:
        index_kind = "教材"
    overview: list[str] = [
        f"# {display_name} {index_kind}索引\n\n",
        (
            "用關鍵字、難度與主題交叉篩選題目。\n\n"
            if has_problem_notes
            else "依章節順序學習 C++，或用關鍵字找教材。\n\n" if lessons_only
            else "選擇教材、題目或章節，即可閱讀內容及原始程式碼。\n\n"
        ),
        '<label class="source-search">\n',
        '  <span>搜尋內容</span>\n',
        '  <input type="search" placeholder="輸入題名、技巧或標籤" autocomplete="off">\n',
        '</label>\n\n',
    ]

    if has_problem_notes:
        overview.extend(
            [
                '<div class="problem-filters" data-problem-filters>\n',
                '  <label>難度<select data-problem-difficulty><option value="all">全部難度</option><option value="easy">簡單</option><option value="medium">中等</option><option value="hard">困難</option></select></label>\n',
                '  <label>主題<select data-problem-topic><option value="all">全部主題</option>\n',
            ]
        )
        for topic in available_topics:
            escaped_topic = html.escape(topic, quote=True)
            overview.append(f'    <option value="{escaped_topic}">{html.escape(topic)}</option>\n')
        overview.extend(
            [
                '  </select></label>\n',
                '  <label>排序<select data-problem-sort><option value="route">預設排序</option><option value="difficulty">難度</option><option value="title">題名</option></select></label>\n',
                '  <button type="button" data-problem-reset>清除條件</button>\n',
                '</div>\n\n',
            ]
        )

    overview.append('<p class="source-count" aria-live="polite"></p>\n\n')

    if markdown_files:
        overview.extend(["## 教材\n\n", '<div class="source-index lesson-index">\n'])
        for markdown_file in markdown_files:
            title = markdown_title(markdown_file)
            search_text = html.escape(f"{title} {markdown_file.stem}".lower(), quote=True)
            overview.extend(
                [
                    f'  <a class="source-card" href="{quote(markdown_file.stem)}/" data-source-search="{search_text}">\n',
                    f'    <strong>{html.escape(title)}</strong>\n',
                    "  </a>\n",
                ]
            )
        source_section_title = "題目與解答" if has_problem_notes else "練習與參考解答"
        overview.append("</div>\n\n")
        if not lessons_only:
            overview.append(f"## {source_section_title}\n\n")
    elif has_problem_notes:
        overview.append("## 題目與解答\n\n")

    entries: list[dict[str, str]] = []
    for source_directory in groups:
        relative_directory = source_directory.relative_to(source_root)
        note = problem_notes.get(source_directory)
        metadata = note[0] if note else {}
        fallback_label = "根目錄" if relative_directory == Path(".") else source_page_title(groups[source_directory][0], source_root)
        label = str(metadata.get("title", fallback_label))
        target = "_root/" if relative_directory == Path(".") else f"{relative_directory.as_posix()}/"
        languages = sorted(
            {"C++" if path.suffix.lower() == ".cpp" else "Python" for path in groups[source_directory]}
        )
        language_badges = "".join(f"<span>{html.escape(language)}</span>" for language in languages)
        searchable_metadata = " ".join(
            str(value)
            for key in ("topics", "patterns", "techniques", "pitfalls")
            for value in metadata.get(key, [])
        )
        filenames = " ".join(path.name for path in groups[source_directory])
        search_text = html.escape(
            f"{relative_directory} {filenames} {label} {' '.join(languages)} {problem_summary(metadata)} {searchable_metadata}".lower(),
            quote=True,
        )
        first_character = label[0].upper() if label and label[0].isalpha() else "#"
        topics = " ".join(str(topic).lower() for topic in metadata.get("topics", []))
        difficulty = str(metadata.get("difficulty", ""))
        route_order = int(metadata.get("order", 999))
        details = ""
        if metadata:
            difficulty_label = DIFFICULTY_LABELS.get(difficulty, "未標示")
            summary = problem_summary(metadata)
            details = (
                f'<span class="problem-card__eyebrow">{html.escape(summary)}</span>'
                f'<span class="problem-card__badges">'
                f'<span class="difficulty difficulty--{difficulty}">{difficulty_label}</span>'
                f'{badges(metadata["topics"][:3])}</span>'
                f'<span class="problem-card__pattern">{html.escape(" · ".join(str(item) for item in metadata["patterns"]))}</span>'
            )
        entries.append(
            {
                "label": html.escape(label),
                "target": html.escape(target, quote=True),
                "languages": language_badges,
                "search": search_text,
                "letter": first_character,
                "topics": html.escape(topics, quote=True),
                "difficulty": html.escape(difficulty, quote=True),
                "difficulty_order": str(DIFFICULTY_ORDER.get(difficulty, 99)),
                "route_order": str(route_order),
                "sort_title": html.escape(label.lower(), quote=True),
                "details": details,
            }
        )

    if has_problem_notes:
        entries.sort(key=lambda entry: (int(entry["route_order"]), entry["sort_title"]))

    if directory_name in JUDGE_DIRECTORIES and not has_problem_notes:
        letters = sorted({entry["letter"] for entry in entries})
        overview.extend(
            [
                '<nav class="source-alphabet" aria-label="按照題號首字母篩選">\n',
                f'  <button type="button" class="is-active" data-source-letter="all" aria-pressed="true">全部 <span>{len(entries)}</span></button>\n',
            ]
        )
        for letter in letters:
            count = sum(entry["letter"] == letter for entry in entries)
            overview.append(
                f'  <button type="button" data-source-letter="{html.escape(letter.lower(), quote=True)}" aria-pressed="false">{html.escape(letter)} <span>{count}</span></button>\n'
            )
        overview.extend(['</nav>\n\n', '<div class="source-groups">\n'])
        for letter in letters:
            letter_value = html.escape(letter.lower(), quote=True)
            overview.extend(
                [
                    f'  <section class="source-group" data-source-group="{letter_value}">\n',
                    f'    <h2 id="letter-{letter_value}" data-letter="{html.escape(letter, quote=True)}">{html.escape(letter)} 系列</h2>\n',
                    '    <div class="source-index">\n',
                ]
            )
            for entry in (item for item in entries if item["letter"] == letter):
                overview.extend(
                    [
                        f'      <a class="source-card" href="{entry["target"]}" data-source-search="{entry["search"]}" data-source-letter="{letter_value}">\n',
                        f'        <strong>{entry["label"]}</strong>\n',
                        f'        <span class="source-languages">{entry["languages"]}</span>\n',
                        "      </a>\n",
                    ]
                )
            overview.extend(["    </div>\n", "  </section>\n"])
        overview.append("</div>\n\n")
    elif not lessons_only:
        index_class = "source-index problem-index" if has_problem_notes else "source-index"
        overview.append(f'<div class="{index_class}" data-problem-index>\n')
        for entry in entries:
            data_attributes = ""
            if has_problem_notes:
                data_attributes = (
                    f' data-problem-topic="{entry["topics"]}"'
                    f' data-problem-difficulty="{entry["difficulty"]}"'
                    f' data-problem-difficulty-order="{entry["difficulty_order"]}"'
                    f' data-problem-route-order="{entry["route_order"]}"'
                    f' data-problem-title="{entry["sort_title"]}"'
                )
            if has_problem_notes and entry["details"]:
                overview.extend(
                    [
                        f'  <article class="source-card problem-card" data-source-search="{entry["search"]}"{data_attributes}>\n',
                        f'    <a class="problem-card__title" href="{entry["target"]}"><strong>{entry["label"]}</strong></a>\n',
                        f'    {entry["details"]}\n',
                        '    <span class="problem-card__actions">\n',
                        f'      <a href="{entry["target"]}#problem">看題目與解析</a>\n',
                        f'      <a href="{entry["target"]}#solution">看解答程式</a>\n',
                        '    </span>\n',
                        "  </article>\n",
                    ]
                )
            else:
                overview.extend(
                    [
                        f'  <a class="source-card" href="{entry["target"]}" data-source-search="{entry["search"]}"{data_attributes}>\n',
                        f'    <strong>{entry["label"]}</strong>\n',
                        f'    <span class="source-languages">{entry["languages"]}</span>\n',
                        "  </a>\n",
                    ]
                )
        overview.append("</div>\n\n")

    return overview


def write_source_index(directory_name: str, display_name: str | None = None) -> None:
    """Create navigable lesson and source-code pages in the disposable build tree."""
    display_name = display_name or directory_name
    source_root = MATERIALS / directory_name
    destination_root = DESTINATION / directory_name
    markdown_files = sorted(
        source_root.glob("*.md"),
        key=lambda path: natural_sort_key(path.name),
    )
    source_files = sorted(
        (path for path in published_paths(source_root) if path.suffix.lower() in SOURCE_SUFFIXES),
        key=lambda path: path.relative_to(source_root).as_posix().lower(),
    )
    groups: dict[Path, list[Path]] = {}
    for source_file in source_files:
        groups.setdefault(source_file.parent, []).append(source_file)

    if not groups and not markdown_files:
        destination_root.mkdir(parents=True, exist_ok=True)
        (destination_root / "index.md").write_text(
            f"# {display_name}\n\n目前還沒有收錄題目。\n", encoding="utf-8"
        )
        return

    problem_notes = {
        directory: metadata
        for directory in groups
        if (metadata := problem_metadata(directory)) is not None
    }
    contests = {}
    if directory_name == "AtCoder":
        contests = atcoder_contests(source_root, list(groups))
        overview = atcoder_overview(source_root, groups, contests)
    else:
        overview = source_overview(source_root, display_name, markdown_files, groups, problem_notes)
    overview.append('<p class="source-empty" hidden>找不到符合的題目。</p>\n')
    destination_root.mkdir(parents=True, exist_ok=True)
    (destination_root / "index.md").write_text("".join(overview), encoding="utf-8")

    sections: dict[Path, list[str]] = {}
    for source_directory, files in groups.items():
        relative_directory = source_directory.relative_to(source_root)
        is_root = relative_directory == Path(".")
        page_directory = destination_root / ("_root" if is_root else relative_directory)
        page_directory.mkdir(parents=True, exist_ok=True)
        note = problem_notes.get(source_directory)
        metadata, lesson_body = note if note else ({}, "")
        file_metadata = per_file_problem_metadata(source_directory) if not note else {}
        title = str(metadata.get("title", "根目錄" if is_root else source_page_title(files[0], source_root)))
        back_link = "../index.md" if is_root else "../" * len(relative_directory.parts) + "index.md"
        page = [f"# {title}\n\n", f"[← 回到程式索引]({back_link})\n\n"]
        in_contest = source_directory.parent in contests
        prefix = ""
        if in_contest:
            prefix = f"{source_directory.name}/"
            label = source_directory.name
            if metadata and title != label:
                label += f" — {title}"
            page = [f"## {label}\n\n"]
            sections[source_directory] = page
        if metadata:
            if not in_contest:
                page.append('<a id="problem"></a>\n\n')
            if lesson_body.strip():
                page.append("### 題目與解析\n\n" if in_contest else "## 題目與解析\n\n")
            difficulty = metadata["difficulty"]
            complexity = metadata.get("complexity", {})
            complexity_items = "".join(
                f'<span><b>{html.escape(str(key))}</b> {html.escape(str(value))}</span>'
                for key, value in complexity.items()
            ) if isinstance(complexity, dict) else ""
            tag_rows = "".join(
                f'  <div class="problem-meta__tag-row"><b>{field.title()}</b><span>{badges(metadata[field], f"problem-tag problem-tag--{field}")}</span></div>\n'
                for field in TAG_FIELDS
                if metadata[field]
            )
            page.extend(
                [
                    '<div class="problem-meta">\n',
                    f'  <div class="problem-meta__top"><span>{html.escape(problem_summary(metadata))}</span><span class="difficulty difficulty--{difficulty}">{DIFFICULTY_LABELS.get(difficulty, "未標示")}</span></div>\n',
                    f'  <div class="problem-meta__tags">\n{tag_rows}  </div>\n',
                    (f'  <div class="problem-meta__complexity">{complexity_items}</div>\n' if complexity_items else ""),
                    '</div>\n\n',
                ]
            )
            if lesson_body.strip():
                page.append(lesson_body.rstrip() + "\n\n")
        image_files = sorted(
            (
                path
                for path in source_directory.rglob("*")
                if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
            ),
            key=lambda path: path.relative_to(source_directory).as_posix().lower(),
        )
        if image_files:
            if not metadata and not in_contest:
                page.extend(['<a id="problem"></a>\n\n', "## 題目\n\n"])
            page.extend(["### 題目圖片與解題筆記\n\n", '<div class="solution-images">\n'])
            for image_file in image_files:
                relative_image = image_file.relative_to(source_directory).as_posix()
                image_url = quote(prefix + relative_image)
                image_label = image_file.stem.replace("_", " ").replace("-", " ")
                escaped_label = html.escape(image_label)
                page.extend(
                    [
                        '  <figure class="solution-image">\n',
                        f'    <a href="{image_url}"><img src="{image_url}" alt="{escaped_label}" loading="lazy"></a>\n',
                        f"    <figcaption>{escaped_label}</figcaption>\n",
                        "  </figure>\n",
                    ]
                )
            page.extend(["</div>\n\n"])
        if not in_contest:
            page.extend(['<a id="solution"></a>\n\n', "## 解答程式\n\n"])
        for source_file in files:
            copied_file = destination_root / source_file.relative_to(source_root)
            source_link = f"../{source_file.name}" if is_root else quote(prefix + source_file.name)
            language = "cpp" if source_file.suffix.lower() == ".cpp" else "python"
            source_text = copied_file.read_text(encoding="utf-8", errors="replace").rstrip()
            source_metadata = file_metadata.get(source_file.stem, metadata)
            source_title = str(source_metadata.get("title", title))
            heading = f"### `{source_file.name}`"
            if source_file.stem in file_metadata:
                heading += f" — {html.escape(source_title)}"
            page.extend(
                [
                    f'<a id="{source_anchor(source_file, contest=in_contest)}"></a>\n\n',
                    f"{heading}\n\n",
                    source_explanation(source_file, source_title, source_metadata, lesson_body),
                    f"[開啟原始檔]({source_link}){{ .source-download }}\n\n",
                    f"````{language}\n{source_text}\n````\n\n",
                ]
            )
        if not in_contest:
            (page_directory / "index.md").write_text("".join(page), encoding="utf-8")

    for contest, problems in contests.items():
        page = [f"# {contest.name}\n\n[← 回到比賽索引](../index.md)\n\n"]
        for problem in problems:
            page.extend(sections[problem])
        (destination_root / contest.name / "index.md").write_text("".join(page), encoding="utf-8")


def write_markdown_index(directory_name: str) -> None:
    """Create a searchable lesson index without editing source Markdown."""
    source_root = MATERIALS / directory_name
    destination_root = DESTINATION / directory_name
    markdown_files = sorted(
        source_root.glob("*.md"),
        key=lambda path: natural_sort_key(path.name),
    )

    overview = [
        f"# {directory_name} 教材索引\n\n",
        "所有教材都由建置程式自動整理；新增 Markdown 後，下次部署便會出現在這裡。\n\n",
        '<label class="source-search">\n',
        '  <span>搜尋教材</span>\n',
        '  <input type="search" placeholder="例如：二分搜尋" autocomplete="off">\n',
        '</label>\n\n',
        '<p class="source-count" aria-live="polite"></p>\n\n',
        '<div class="source-index lesson-index">\n',
    ]

    for markdown_file in markdown_files:
        title = markdown_title(markdown_file)
        target = f"{quote(markdown_file.stem)}/"
        search_text = html.escape(f"{title} {markdown_file.stem}".lower(), quote=True)
        overview.extend(
            [
                f'  <a class="source-card" href="{target}" data-source-search="{search_text}">\n',
                f'    <strong>{html.escape(title)}</strong>\n',
                "  </a>\n",
            ]
        )

    overview.extend(['</div>\n\n', '<p class="source-empty" hidden>找不到符合的教材。</p>\n'])
    destination_root.mkdir(parents=True, exist_ok=True)
    (destination_root / "index.md").write_text("".join(overview), encoding="utf-8")


def write_file_index(directory_name: str) -> None:
    """Create a fallback index for categories containing downloadable files."""
    source_root = MATERIALS / directory_name
    destination_root = DESTINATION / directory_name
    files = sorted(
        (
            path for path in published_paths(source_root)
            if path.is_file()
            and path.suffix.lower() in PUBLISHED_SUFFIXES
            and path.suffix.lower() not in IMAGE_SUFFIXES
        ),
        key=lambda path: path.relative_to(source_root).as_posix().lower(),
    )
    overview = [
        f"# {display_name(directory_name)} 索引\n\n",
        "此分類中的檔案由建置程式自動整理。\n\n",
        '<div class="source-index">\n',
    ]
    for path in files:
        relative = path.relative_to(source_root).as_posix()
        overview.extend(
            [
                f'  <a class="source-card" href="{quote(relative)}">\n',
                f'    <strong>{html.escape(path.name)}</strong>\n',
                f'    <span class="lesson-filename">{html.escape(relative)}</span>\n',
                "  </a>\n",
            ]
        )
    overview.append("</div>\n")
    destination_root.mkdir(parents=True, exist_ok=True)
    (destination_root / "index.md").write_text("".join(overview), encoding="utf-8")


def write_program_catalog() -> None:
    """Build a curated cross-source catalogue where topics are first-class filters."""
    grouped_entries: dict[tuple[str, str, str], dict] = {}
    for material_directory in material_directories():
        source_files = sorted(
            (path for path in published_paths(material_directory) if path.suffix.lower() in SOURCE_SUFFIXES),
            key=lambda path: path.relative_to(material_directory).as_posix().lower(),
        )
        source_directories = {path.parent for path in source_files}
        contests = atcoder_contests(material_directory, list(source_directories)) if material_directory.name == "AtCoder" else {}
        manifest_directories = {
            path.parent for path in published_paths(material_directory, "_problems.yml")
        }
        metadata_by_directory: dict[Path, tuple[dict, dict[str, dict]]] = {}
        for directory in source_directories | manifest_directories:
            directory_note = problem_metadata(directory)
            metadata_by_directory[directory] = (
                (directory_note[0], {})
                if directory_note
                else ({}, per_file_problem_metadata(directory))
            )
        for source_file in source_files:
            relative_parent = source_file.parent.relative_to(material_directory)
            directory_metadata, per_file_metadata = metadata_by_directory[source_file.parent]
            file_metadata = per_file_metadata.get(source_file.stem, {})
            # Publish code immediately. Explicit notes still go through validation.
            metadata = directory_metadata or file_metadata or {
                "title": (
                    relative_parent.as_posix()
                    if relative_parent != Path(".") and source_file.stem.lower() in {"main", "solution"}
                    else source_file.stem
                ),
                "difficulty": "unrated",
                "topics": [],
                "patterns": [],
                "techniques": [],
            }
            title = str(metadata["title"])
            language = LANGUAGE_NAMES[source_file.suffix.lower()]
            topics = [str(value) for value in metadata["topics"]]
            patterns = [str(value) for value in metadata["patterns"]]
            techniques = [str(value) for value in metadata["techniques"]]
            page_directory = "_root" if relative_parent == Path(".") else relative_parent.as_posix()
            in_contest = source_file.parent.parent in contests
            target = relative_parent.parent.as_posix() if in_contest else page_directory
            href = f'../{quote(material_directory.name)}/{quote(target)}/#{source_anchor(source_file, contest=in_contest)}'
            # Curated problem metadata identifies all implementations as one
            # problem. For loose exercise folders, the filename stem is the
            # safest cross-language identity.
            identity = title if directory_metadata else source_file.stem.lower()
            key = (material_directory.name, page_directory, identity)
            if key not in grouped_entries:
                grouped_entries[key] = {
                    "title": title,
                    "source": display_name(material_directory.name),
                    "directory": relative_parent.as_posix(),
                    "languages": [],
                    "filenames": [],
                    "topics": [],
                    "patterns": [],
                    "techniques": [],
                    "difficulty": str(metadata["difficulty"]),
                    "href": href,
                }
            entry = grouped_entries[key]
            entry["languages"].append(language)
            entry["filenames"].append(source_file.name)
            entry["topics"].extend(topics)
            entry["patterns"].extend(patterns)
            entry["techniques"].extend(techniques)

    entries = list(grouped_entries.values())
    for entry in entries:
        entry["languages"] = sorted(set(entry["languages"]))
        for field in TAG_FIELDS:
            entry[field] = list(dict.fromkeys(entry[field]))
        semantic_tags = [
            tag
            for field in TAG_FIELDS
            for tag in entry[field]
        ]
        entry["search"] = " ".join(
            [
                entry["title"], entry["source"], entry["directory"], *entry["filenames"], *entry["languages"],
                *searchable_tag_terms(semantic_tags),
            ]
        ).lower()

    entries.sort(key=lambda item: (item["source"].lower(), item["title"].lower()))
    all_tags = {tag for entry in entries for tag in entry["topics"]}
    popular_tags = sorted(
        all_tags,
        key=lambda tag: (
            -sum(tag in entry["topics"] for entry in entries),
            tag.lower(),
        ),
    )
    sources = {entry["source"] for entry in entries}
    sources.update(display_name(name) for name in JUDGE_DIRECTORIES if (MATERIALS / name).is_dir())
    featured_tags = popular_tags[:12]
    more_tags = [tag for tag in popular_tags if tag not in featured_tags]

    page = [
        "# 程式標籤搜尋\n\n",
        "搜尋題名、檔名或解題技巧，再用來源、難度與標籤縮小範圍；點欄位名稱可排序。C++ 與 Python 解法合併為同一題。\n\n",
        '<div class="program-catalog" data-program-catalog>\n',
        '<div class="program-toolbar">\n',
        '<label class="source-search program-search">\n',
        '  <span>關鍵字</span>\n',
        '  <input type="search" placeholder="題名、檔名或技巧，例如 binary search" autocomplete="off" aria-label="搜尋程式">\n',
        '</label>\n\n',
        '<div class="problem-filters program-filters" data-program-filters>\n',
        '  <label>來源<select data-program-source><option value="all">全部來源</option>\n',
    ]
    for source in sorted(sources, key=str.lower):
        page.append(f'    <option value="{html.escape(source, quote=True)}">{html.escape(source)}</option>\n')
    page.extend(['  </select></label>\n', '  <label>難度<select data-program-difficulty><option value="all">全部難度</option>\n'])
    for difficulty, label in DIFFICULTY_LABELS.items():
        count = sum(entry["difficulty"] == difficulty for entry in entries)
        page.append(f'    <option value="{difficulty}">{label}（{count}）</option>\n')
    unrated_count = sum(entry["difficulty"] == "unrated" for entry in entries)
    page.append(f'    <option value="unrated">未標示（{unrated_count}）</option>\n')
    page.extend(
        [
            '  </select></label>\n',
            '  <button type="button" data-program-reset>清除條件</button>\n',
            '</div>\n\n',
            '</div>\n\n',
            '<section class="program-tags" aria-labelledby="program-tags-heading">\n',
            '  <div class="program-tags__heading">\n',
            '    <strong id="program-tags-heading">常用 Topics</strong>\n',
            '    <span data-program-selection>尚未選取 Topic</span>\n',
            '  </div>\n',
            '<div class="tag-cloud tag-cloud--featured" data-program-tag-cloud aria-label="常用標籤篩選">\n',
        ]
    )
    for tag in featured_tags:
        count = sum(tag in entry["topics"] for entry in entries)
        tone = sum(map(ord, tag.lower())) % 6
        page.append(
            f'  <button class="tag-tone-{tone}" type="button" data-program-tag="{html.escape(tag, quote=True)}" aria-pressed="false">'
            f'{html.escape(tag)} <span>{count}</span></button>\n'
        )
    page.extend(['</div>\n', '<details class="program-tag-drawer">\n', f'  <summary>瀏覽其他 {len(more_tags)} 個 Topics</summary>\n', '  <div class="tag-cloud" aria-label="其他 Topic 篩選">\n'])
    for tag in more_tags:
        count = sum(tag in entry["topics"] for entry in entries)
        tone = sum(map(ord, tag.lower())) % 6
        page.append(
            f'    <button class="tag-tone-{tone}" type="button" data-program-tag="{html.escape(tag, quote=True)}" aria-pressed="false">'
            f'{html.escape(tag)} <span>{count}</span></button>\n'
        )
    page.extend(
        [
            '  </div>\n',
            '</details>\n',
            '</section>\n\n',
            '<div class="program-results-heading">\n',
            '  <strong>搜尋結果</strong>\n',
            '  <p class="source-count" aria-live="polite"></p>\n',
            '</div>\n\n',
            '<div class="program-table-wrap">\n',
            '<table class="program-table">\n',
            '  <thead>\n',
            '    <tr>\n',
            '      <th scope="col" aria-sort="ascending"><button type="button" data-program-sort="title">題目<span aria-hidden="true"></span></button></th>\n',
            '      <th scope="col"><button type="button" data-program-sort="source">來源<span aria-hidden="true"></span></button></th>\n',
            '      <th scope="col"><button type="button" data-program-sort="language">語言<span aria-hidden="true"></span></button></th>\n',
            '      <th scope="col"><button type="button" data-program-sort="difficulty">難度<span aria-hidden="true"></span></button></th>\n',
            '      <th scope="col">Topics</th>\n',
            '    </tr>\n',
            '  </thead>\n',
            '  <tbody data-program-index>\n',
        ]
    )
    for entry in entries:
        tag_value = "|".join(entry["topics"])
        tag_markup = badges(entry["topics"], "code-tag code-tag--topics")
        language_markup = " / ".join(entry["languages"])
        difficulty = entry["difficulty"]
        difficulty_label = DIFFICULTY_LABELS.get(difficulty, "未標示")
        page.extend(
            [
                f'    <tr class="source-card program-row" data-source-search="{html.escape(entry["search"], quote=True)}" data-program-title="{html.escape(entry["title"].lower(), quote=True)}" data-program-source="{html.escape(entry["source"], quote=True)}" data-program-language="{html.escape(language_markup, quote=True)}" data-program-difficulty="{difficulty}" data-program-tags="{html.escape(tag_value, quote=True)}">\n',
                f'      <td class="program-table__title"><a href="{entry["href"]}"><strong>{html.escape(entry["title"])}</strong></a></td>\n',
                f'      <td>{html.escape(entry["source"])}</td>\n',
                f'      <td class="program-table__language">{html.escape(language_markup)}</td>\n',
                f'      <td><span class="program-card__difficulty difficulty--{difficulty}">{difficulty_label}</span></td>\n',
                f'      <td><span class="program-card__tags">{tag_markup}</span></td>\n',
                '    </tr>\n',
            ]
        )
    page.extend(['  </tbody>\n', '</table>\n', '</div>\n\n', '<p class="source-empty" hidden>找不到符合條件的程式。試著減少關鍵字或清除一個標籤。</p>\n', '</div>\n'])
    destination = DESTINATION / "programs"
    destination.mkdir(parents=True, exist_ok=True)
    (destination / "index.md").write_text("".join(page), encoding="utf-8")


def write_generated_config() -> None:
    """Group platform shortcuts while retaining automatically discovered folders."""
    base_config = (ROOT / "mkdocs.yml").read_text(encoding="utf-8")
    base_config = re.sub(r"(?ms)^nav:\s*\n.*\Z", "", base_config).rstrip()

    nav = [
        "",
        "nav:",
        '  - "首頁": "index.md"',
        '  - "C++ 學習路線": "roadmap.md"',
        '  - "程式標籤搜尋": "programs/index.md"',
    ]
    courses = {"APCS": "APCS", "snakify": "Snakify C++", "ITS Python": "ITS Python", "TQC python": "TQC Python"}
    practice = {
        "Butterfly flying practice": "BFP", "AtCoder": "AtCoder", "codecat": "CodeCat",
        "CSES_problem_set": "CSES", "leetcode": "LeetCode", "ZeroJudge": "ZeroJudge",
    }
    directories = {path.name: path for path in material_directories()}
    for name, path in directories.items():
        if name not in courses and name not in practice:
            has_code = any(
                f.is_file() and f.suffix.lower() in SOURCE_SUFFIXES
                for f in path.rglob("*")
            )
            group = practice if has_code else courses
            group[name] = display_name(name)

    for heading, sections in [("學習教材", courses), ("練習與題解", practice)]:
        entries = []
        for name, title in sections.items():
            if name in directories:
                entries.extend(material_navigation(directories[name], title))
        if entries:
            nav.append(f'  - "{heading}":')
            nav.extend("  " + line for line in entries)

    nav.extend([
        '  - "解答專區":',
        '    - "Snakify C++ 解答": "snakify-answers/index.md"',
        '    - "TQC Python 解答": "tqc-answers/index.md"',
        '  - "其他工具":',
        '    - "Butterfly Judger ↗": "https://danny-owo.github.io/butterfly_judger/"',
        "",
    ])
    GENERATED_CONFIG.write_text(base_config + "\n" + "\n".join(nav), encoding="utf-8")


def material_navigation(material_directory: Path, section_title: str) -> list[str]:
    directory_name = material_directory.name
    nav = []
    markdown_files = sorted(
        (MATERIALS / directory_name).glob("*.md"),
        key=lambda path: natural_sort_key(path.name),
    )
    source_files = [
        path for path in published_paths(material_directory)
        if path.is_file() and path.suffix.lower() in SOURCE_SUFFIXES
    ]
    nav.append(f"  - {json.dumps(section_title, ensure_ascii=False)}:")
    if markdown_files and not source_files:
        nav.append(f"      - \"教材索引\": {json.dumps(f'{directory_name}/index.md', ensure_ascii=False)}")
        for markdown_file in markdown_files:
            title = json.dumps(markdown_title(markdown_file), ensure_ascii=False)
            target = json.dumps(f"{directory_name}/{markdown_file.name}", ensure_ascii=False)
            nav.append(f"      - {title}: {target}")
        return nav
    source_directories = sorted(
        (
            directory for directory in published_paths(material_directory)
            if directory.is_dir()
            and any(path.suffix.lower() in SOURCE_SUFFIXES for path in directory.glob("*"))
        ),
        key=lambda path: (
            source_directory_sort_key(path, material_directory)[0],
            natural_sort_key(path.relative_to(material_directory).as_posix()),
        ),
    )
    index_label = "教材與程式索引" if markdown_files else ("程式索引" if source_files or directory_name in JUDGE_DIRECTORIES else "檔案索引")
    if directory_name == "AtCoder":
        index_label = "比賽索引"
    if directory_name == "snakify":
        index_label = "教材索引"
    nav.append(f"      - {json.dumps(index_label, ensure_ascii=False)}: {json.dumps(f'{directory_name}/index.md', ensure_ascii=False)}")
    for markdown_file in markdown_files:
        title = json.dumps(markdown_title(markdown_file), ensure_ascii=False)
        target = json.dumps(f"{directory_name}/{markdown_file.name}", ensure_ascii=False)
        nav.append(f"      - {title}: {target}")
    if any(path.parent == material_directory for path in source_files):
        nav.append(f'      - "根目錄程式": "{directory_name}/_root/index.md"')
    if directory_name == "AtCoder":
        contests = atcoder_contests(material_directory, source_directories)
        for contest in contests:
            nav.append(f'      - {json.dumps(contest.name)}: {json.dumps(f"AtCoder/{contest.name}/index.md")}')
        for directory in source_directories:
            if directory.parent not in contests:
                relative = directory.relative_to(material_directory).as_posix()
                nav.append(f'      - {json.dumps(relative)}: {json.dumps(f"AtCoder/{relative}/index.md")}')
    elif directory_name in JUDGE_DIRECTORIES:
        for letter in sorted({directory.name[0].upper() for directory in source_directories}):
            nav.append(f'      - "{letter} 系列":')
            for directory in (item for item in source_directories if item.name[0].upper() == letter):
                relative = directory.relative_to(material_directory).as_posix()
                nav.append(
                    f"          - {json.dumps(relative, ensure_ascii=False)}: "
                    f"{json.dumps(f'{directory_name}/{relative}/index.md', ensure_ascii=False)}"
                )
    elif directory_name == "CSES_problem_set":
        for chapter_title in [title for _, title in CSES_CHAPTERS] + ["其他題目"]:
            chapter_directories = [
                directory
                for directory in source_directories
                if cses_chapter(directory, material_directory) == chapter_title
            ]
            if not chapter_directories:
                continue
            nav.append(f"      - {json.dumps(chapter_title, ensure_ascii=False)}:")
            for directory in chapter_directories:
                relative = directory.relative_to(material_directory).as_posix()
                note = problem_metadata(directory)
                item_title = str(note[0]["title"]) if note else directory.name
                nav.append(
                    f"          - {json.dumps(item_title, ensure_ascii=False)}: "
                    f"{json.dumps(f'{directory_name}/{relative}/index.md', ensure_ascii=False)}"
                )
    else:
        for directory in source_directories:
            relative = directory.relative_to(material_directory).as_posix()
            note = problem_metadata(directory)
            item_title = str(note[0]["title"]) if note else relative
            nav.append(
                f"      - {json.dumps(item_title, ensure_ascii=False)}: "
                f"{json.dumps(f'{directory_name}/{relative}/index.md', ensure_ascii=False)}"
            )
    return nav


def main() -> None:
    if DESTINATION.exists():
        shutil.rmtree(DESTINATION)
    DESTINATION.mkdir()

    # MkDocs expects the homepage to be named index.md. Keep README.md untouched.
    shutil.copy2(ROOT / "README.md", DESTINATION / "index.md")
    normalize_markdown_tables(DESTINATION / "index.md")

    shutil.copytree(ROOT / "website", DESTINATION, dirs_exist_ok=True)

    for material_directory in material_directories():
        directory_name = material_directory.name
        copy_published_files(material_directory, DESTINATION / directory_name)
        has_source_files = any(
            path.is_file() and path.suffix.lower() in SOURCE_SUFFIXES
            for path in published_paths(material_directory)
        )
        if has_source_files or directory_name in JUDGE_DIRECTORIES or directory_name == "snakify":
            write_source_index(directory_name, display_name(directory_name))
        elif any(material_directory.glob("*.md")):
            write_markdown_index(directory_name)
        else:
            write_file_index(directory_name)
    write_program_catalog()
    write_generated_config()


if __name__ == "__main__":
    main()
