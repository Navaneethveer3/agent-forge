
from pathlib import Path
from langchain.tools import tool


def create_qa_file_tools(project_path: str):

    ROOT = Path(project_path).resolve()
    TEST_ROOT = (ROOT / "tests").resolve()

    def get_safe_test_path(file_path: str) -> Path:

        path = Path(file_path)

        if path.is_absolute():
            raise ValueError("Absolute paths are not allowed.")

        resolved = (ROOT / path).resolve()

        if not resolved.is_relative_to(TEST_ROOT):
            raise ValueError(
                "QA can only create or modify files inside tests/."
            )

        return resolved

    @tool
    def write_test_files(files: list[dict[str, str]]) -> str:
        """
        Create or overwrite multiple test files inside tests/.

        Each item contains:
        - path: Path relative to project root, e.g. tests/test_user.py
        - content: Complete test file content.
        """
        written = []
        errors = []

        for file in files:
            try:
                path = get_safe_test_path(file["path"])

                path.parent.mkdir(parents=True, exist_ok=True)

                path.write_text(
                    file["content"],
                    encoding="utf-8"
                )

                written.append(file["path"])

            except Exception as e:
                errors.append(
                    f"{file.get('path', 'unknown')}: {str(e)}"
                )

        return f"Written: {written}\nErrors: {errors}"

    @tool
    def edit_test_files(files: list[dict[str, str]]) -> str:
        """
        Edit existing test files using exact text replacement.

        Each item contains:
        - path
        - old_text
        - new_text

        Each old_text must occur exactly once.
        All edits are validated before writing any file.
        """
        changes = {}
        errors = []

        for file in files:
            try:
                path = get_safe_test_path(file["path"])

                if not path.is_file():
                    raise FileNotFoundError("Test file does not exist.")

                content = path.read_text(encoding="utf-8")
                old_text = file["old_text"]

                if not old_text:
                    raise ValueError("old_text cannot be empty.")

                if content.count(old_text) != 1:
                    raise ValueError(
                        "old_text must occur exactly once."
                    )

                changes[path] = content.replace(
                    old_text,
                    file["new_text"],
                    1
                )

            except Exception as e:
                errors.append(
                    f"{file.get('path', 'unknown')}: {str(e)}"
                )

        if errors:
            return f"No files modified. Errors: {errors}"

        updated = []

        for path, content in changes.items():
            try:
                path.write_text(content, encoding="utf-8")
                updated.append(str(path.relative_to(ROOT)))

            except Exception as e:
                errors.append(f"{path}: {str(e)}")

        return f"Updated: {updated}\nErrors: {errors}"

    return [
        write_test_files,
        edit_test_files
    ]
