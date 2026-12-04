import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESOURCES = (
    ROOT
    / "Packages"
    / "TalkifyResources"
    / "Sources"
    / "TalkifyResources"
    / "Resources"
    / "Localization"
)
STATE_PATH = ROOT / "Scripts" / "localization-state.json"
ENTRY_PATTERN = re.compile(
    r'^[ \t]*"(?P<key>(?:\\.|[^"\\])*)"[ \t]*=[ \t]*'
    r'"(?P<value>(?:\\.|[^"\\])*)"[ \t]*;[ \t]*(?://.*)?(?:\r?\n|$)',
    re.MULTILINE,
)


def decode(value):
    return json.loads(f'"{value}"')


def read_entries(path):
    entries = {}
    for match in ENTRY_PATTERN.finditer(path.read_text(encoding="utf-8")):
        key = decode(match.group("key"))
        if key in entries:
            raise ValueError(f"Duplicate key '{key}' in {path}")
        entries[key] = decode(match.group("value"))
    return entries


def default_value(key, entries_by_language):
    english = entries_by_language.get("en", {}).get(key)
    if english:
        return english
    for language in sorted(entries_by_language):
        value = entries_by_language[language].get(key)
        if value:
            return value
    return ""


def remove_entries(content, keys):
    return ENTRY_PATTERN.sub(
        lambda match: "" if decode(match.group("key")) in keys else match.group(0),
        content,
    )


def sync_table(table_name, language_dirs, previous_tables):
    paths = {
        language: directory / f"{table_name}.strings"
        for language, directory in language_dirs
    }
    entries_by_language = {
        language: read_entries(path)
        for language, path in paths.items()
        if path.exists()
    }
    previous = previous_tables.get(table_name, {})
    deleted_keys = set()
    for language, previous_keys in previous.items():
        current_keys = set(entries_by_language.get(language, {}))
        deleted_keys.update(set(previous_keys) - current_keys)

    current_keys = set().union(*(entries.keys() for entries in entries_by_language.values()))
    synchronized_keys = current_keys - deleted_keys

    for language in sorted(paths):
        path = paths[language]
        entries = entries_by_language.get(language, {})
        removed = set(entries) & deleted_keys
        missing = sorted(synchronized_keys - set(entries))
        if not path.exists() and not missing:
            continue

        content = path.read_text(encoding="utf-8") if path.exists() else ""
        if removed:
            content = remove_entries(content, removed)
        if content and not content.endswith("\n"):
            content += "\n"

        for key in missing:
            value = default_value(key, entries_by_language)
            encoded_key = json.dumps(key, ensure_ascii=False)
            encoded_value = json.dumps(value, ensure_ascii=False)
            content += f"{encoded_key} = {encoded_value};\n"

        if not path.exists() or content != path.read_text(encoding="utf-8"):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        if removed or missing:
            print(
                f"{path.relative_to(ROOT)}: "
                f"added {len(missing)}, removed {len(removed)}."
            )

    return {
        language: sorted(synchronized_keys)
        for language in paths
    }


def main():
    language_dirs = sorted(
        (path.stem, path)
        for path in RESOURCES.glob("*.lproj")
        if path.is_dir()
    )
    previous_state = (
        json.loads(STATE_PATH.read_text(encoding="utf-8"))
        if STATE_PATH.exists()
        else {}
    )
    previous_tables = previous_state.get("tables", {})
    table_names = {
        path.stem
        for _, language_dir in language_dirs
        for path in language_dir.glob("*.strings")
    }
    table_names.update(previous_tables)

    state = {"tables": {}}
    for table_name in sorted(table_names):
        synchronized = sync_table(table_name, language_dirs, previous_tables)
        if any(synchronized.values()):
            state["tables"][table_name] = synchronized

    STATE_PATH.write_text(
        json.dumps(state, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
