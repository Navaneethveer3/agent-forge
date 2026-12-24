from pathlib import Path
from langchain.tools import tool

def create_developer_file_tools(project_path : str, allow_deployment : bool = False):
    ROOT = Path(project_path).resolve()
    DEPLOYMENT_FILE_NAMES = {"dockerfile", "docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml"}
    TEST_DIR_NAMES = {"test", "tests", "__tests__", "e2e", "spec"}
    TEST_CONFIG_NAMES = {"conftest.py", "pytest.ini", "tox.ini"}
    TEST_CONFIG_PREFIXES = ("jest.config.", "vitest.config.", "playwright.config.", "cypress.config.")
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
    }


    def is_test_path(rel_path : Path) -> bool:
        parts_lower = [part.lower() for part in rel_path.parts]
        if any(part in TEST_DIR_NAMES for part in parts_lower):
            return True
        name = rel_path.name.lower()
        if name in TEST_CONFIG_NAMES or name.startswith(TEST_CONFIG_PREFIXES):
            return True
        if name.startswith("test_") or name.endswith("_test.py"):
            return True
        if ".test." in name or ".spec." in name:
            return True
        return False

    def get_safe_path(file_path : str):
        """
        Resolve a path and ensure it stays inside the project directory
        """
        file_path = file_path.lstrip("/\\")
        path = Path(file_path)

        if path.is_absolute():
            raise ValueError("Absolute paths are not allowed.")
        
        resolved_path = (ROOT/path).resolve()

        if not resolved_path.is_relative_to(ROOT):
            raise ValueError(f"Access outside project directory is not allowed : {file_path}")
        
        return resolved_path

    @tool
    def inspect_project(max_depth : int = 3, max_entries : int = 50):
        """
        Inspect the project directory structure in one operation.

        Returns directories and files with their relative paths and
        file sizes. Skips common generated and dependency directories.

        max_depth controls how deeply the directory tree is inspected.
        max_entries limits the total number of returned entries.
        """
        
        if not 0 <= max_depth <= 10:
            return "max_depth must be between 0 and 10"
        if not 1 <= max_entries <= 50:
            return "max_entries must be between 1 and 50"
        
        results = []
        truncated = False

        for current_dir, dirs, files in __import__("os").walk(ROOT):
            current_path = Path(current_dir)
            relative_dir = current_path.relative_to(ROOT)

            depth = len(relative_dir.parts)

            dirs[:] = sorted(
                d for d in dirs
                if d.lower() not in IGNORED_DIR_NAMES
            )

            if depth>=max_depth:
                dirs[:] = []
            
            for directory in dirs:
                path = current_path/directory
                relative =  path.relative_to(ROOT)

                results.append(f"[DIR] {relative}")

                if len(results) >= max_entries:
                    truncated = True
                    break
            
            if truncated:
                break

            for filename in sorted(files):
                path = current_path/filename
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
            output += (f"\n\nOutput truncated at {max_entries} entries.")
        
        return (f"PROJECT STRUCTURE : \n {output}")

    @tool
    def read_files(paths: list[str]):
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
                    raise FileNotFoundError(
                        "File does not exist."
                    )

                content = file_path.read_text(
                    encoding="utf-8"
                )

                remaining = MAX_TOTAL_CHARS - total_chars

                if remaining <= 0:
                    errors.append(
                        "Total output limit reached. "
                        "Remaining files were not read."
                    )
                    break

                limit = min(MAX_FILE_CHARS, remaining)

                if len(content) > limit:
                    content = (
                        content[:limit]
                        + "\n\n[CONTENT TRUNCATED]"
                    )

                total_chars += len(content)

                results.append(
                    f"\n{'=' * 60}\n"
                    f"FILE: {relative_path}\n"
                    f"{'=' * 60}\n"
                    f"{content}"
                )

            except Exception as e:
                errors.append(
                    f"{relative_path}: {str(e)}"
                )

        output = "\n".join(results)

        if errors:
            output += (
                "\n\nREAD ERRORS:\n"
                + "\n".join(errors)
            )

        return output or "No file contents could be retrieved."
    
    @tool
    def create_directories(directories : list[str]):
        """
        Create multiple directories inside the project workspace.

        Pass directory paths relative to the project root.
        Example : ["src", "src/services", "tests", "docs"]
        """

        created = []
        errors = []

        for directory in directories:
            try :
                path = get_safe_path(directory)
                rel = path.relative_to(ROOT)
                if is_test_path(rel):
                    raise ValueError("Test directories belong to the QA Agent and cannot be created by the Developer.")
                path.mkdir(parents=True, exist_ok=True)
                created.append(directory)
            except Exception as e:
                errors.append(f"{directory} : {str(e)}")
        
        return (
            f"Created directories : {created}\n"
            f"Errors : {errors}"
        )

    @tool
    def write_files(files : list[dict[str, str]]):
        """
        Create or overwrite multiple files in one operation.

        Each item must contain:
        - path : File path relative to project root.
        - content : Complete file content.

        Parent directories are created automatically.
        """

        written = []
        errors = []

        for file in files:
            try:
                file_path = get_safe_path(file["path"])
                rel = file_path.relative_to(ROOT)
                if not allow_deployment and file_path.name.lower() in DEPLOYMENT_FILE_NAMES:
                    raise ValueError("Deployment/Docker files are not allowed unless explicitly requested.")
                if is_test_path(rel):
                    raise ValueError("Test files belong to the QA Agent and cannot be created by the Developer.")
                content = file["content"]
                file_path.parent.mkdir(parents=True, exist_ok=True)
                file_path.write_text(content, encoding="utf-8")
                written.append(file["path"])
            
            except Exception as e:
                errors.append(
                    f"{file.get('path', 'unknown')} : {str(e)}"
                )
        
        return (
            f"Successfully written files : {written}\n"
            f"Errors : {errors}"
        )

    
    @tool
    def edit_files(files : list[dict[str, str]]):
        """
        Edit multiple existing files using exact text replacement.

        Each item must contain:
        - path: Existing file path relative to project root.
        - old_text: Exact text to find.
        - new_text: Replacement text.

        The old_text must occur exactly once in each file.
        All replacements are validated before any files are written.
        """

        updated_content = {}
        errors = []

        for file in files:
            try:
                file_path = get_safe_path(file["path"])
                if not file_path.is_file():
                    raise FileNotFoundError("File does not exist.")
                
                content = file_path.read_text(encoding="utf-8")
                old_text = file["old_text"]
                new_text = file["new_text"]

                if not old_text:
                    raise ValueError("old_text cannot be empty")
                
                occurences = content.count(old_text)

                if occurences!=1:
                    raise ValueError(
                        f"Expected exactly one match, found {occurences}"
                    )
                
                updated_content[file_path] = content.replace(old_text, new_text, 1)
            
            except Exception as e:
                errors.append(f"{file.get('path','unknown')} : {str(e)}")
            
        
        if errors:
            return (
                "No files were modified because validation failed.\n"
                f"Errors : {errors}"
            )
        
        updated = []

        for file_path, content in updated_content.items():
            try:
                file_path.write_text(content, encoding="utf-8")
                updated.append(str(file_path.relative_to(ROOT)))
            
            except Exception as e:
                errors.append(f"{file_path} : {str(e)}")
        
        return (
            f"Successfully updated files : {updated}\n"
            f"Errors : {errors}"
        )
    
    return [
        inspect_project,
        read_files,
        create_directories,
        write_files,
        edit_files
    ]