import os
from pathlib import Path
from langchain.tools import tool


def create_reviewer_file_tools(project_path: str):
    """Create batched read-only inspection tools for the Reviewer agent."""

    ROOT = Path(project_path).resolve()
    IGNORED_DIR_NAMES = {
        ".git",
        ".venv",
        "venv",
        "__pycache__",
        "node_modules",
        ".idea",
        ".vscode",
        "dist",
        "build",
        ".next",
        "large_tool_results",
    }

    def get_safe_path(file_path: str) -> Path:
        """Resolve a path and ensure it stays inside the project directory."""
        file_path = file_path.lstrip("/\\")
        path = Path(file_path)

        if path.is_absolute():
            raise ValueError("Absolute paths are not allowed.")

        resolved_path = (ROOT / path).resolve()

        if not resolved_path.is_relative_to(ROOT):
            raise ValueError(
                f"Access outside project directory is not allowed: {file_path}"
            )

        return resolved_path

    @tool
    def inspect_directories(max_depth: int = 3, max_entries: int = 50) -> str:
        """
        Inspect the project directory structure in one operation.

        Returns directories and files with their relative paths and
        file sizes. Skips common generated and dependency directories.

        max_depth controls how deeply the directory tree is inspected (0-10).
        max_entries limits the total number of returned entries (1-50).
        """
        if not 0 <= max_depth <= 10:
            return "max_depth must be between 0 and 10"
        if not 1 <= max_entries <= 50:
            return "max_entries must be between 1 and 50"

        results = []
        truncated = False

        for current_dir, dirs, files in os.walk(ROOT):
            current_path = Path(current_dir)
            relative_dir = current_path.relative_to(ROOT)
            depth = len(relative_dir.parts)

            dirs[:] = sorted(
                d for d in dirs
                if d.lower() not in IGNORED_DIR_NAMES
            )

            if depth >= max_depth:
                dirs[:] = []

            for directory in dirs:
                path = current_path / directory
                relative = path.relative_to(ROOT)
                results.append(f"[DIR] {relative}")

                if len(results) >= max_entries:
                    truncated = True
                    break

            if truncated:
                break

            for filename in sorted(files):
                path = current_path / filename
                relative = path.relative_to(ROOT)

                try:
                    size = path.stat().st_size
                except OSError:
                    size = "unknown"

                results.append(f"[FILE] {relative} ({size} bytes)")

                if len(results) >= max_entries:
                    truncated = True
                    break

            if truncated:
                break

        output = "\n".join(results)

        if not output:
            output = "The project directory is empty."
        if truncated:
            output += f"\n\nOutput truncated at {max_entries} entries."

        return f"PROJECT STRUCTURE:\n{output}"

    @tool
    def read_files(paths: list[str]) -> str:
        """
        Read multiple project files in one operation.

        Provide file paths relative to the project root.

        Example:
        ["src/main.py", "src/services/task.py"]

        Limits each file and the total returned content to avoid
        excessively large tool responses.
        """
        if not paths:
            return "No file paths provided."

        if len(paths) > 30:
            return "Maximum 30 files can be read per operation."

        results = []
        errors = []
        total_chars = 0

        MAX_FILE_CHARS = 15000
        MAX_TOTAL_CHARS = 50000

        for relative_path in paths:
            try:
                file_path = get_safe_path(relative_path)

                if not file_path.is_file():
                    raise FileNotFoundError("File does not exist.")

                content = file_path.read_text(encoding="utf-8", errors="replace")

                remaining = MAX_TOTAL_CHARS - total_chars
                if remaining <= 0:
                    errors.append(
                        "Total output limit reached. Remaining files were not read."
                    )
                    break

                limit = min(MAX_FILE_CHARS, remaining)
                if len(content) > limit:
                    content = content[:limit] + "\n\n[CONTENT TRUNCATED]"

                total_chars += len(content)

                results.append(
                    f"\n{'=' * 60}\n"
                    f"FILE: {relative_path}\n"
                    f"{'=' * 60}\n"
                    f"{content}"
                )

            except Exception as e:
                errors.append(f"{relative_path}: {str(e)}")

        output = "\n".join(results)

        if errors:
            output += "\n\nREAD ERRORS:\n" + "\n".join(errors)

        return output or "No file contents could be retrieved."

    return [
        inspect_directories,
        read_files,
    ]
