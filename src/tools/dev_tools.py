from pathlib import Path
from langchain.tools import tool

def create_developer_file_tools(project_path : str, allow_deployment : bool = False):
    ROOT = Path(project_path).resolve()
    DEPLOYMENT_FILE_NAMES = {"dockerfile", "docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml"}
    TEST_DIR_NAMES = {"test", "tests", "__tests__", "e2e", "spec"}
    TEST_CONFIG_NAMES = {"conftest.py", "pytest.ini", "tox.ini"}
    TEST_CONFIG_PREFIXES = ("jest.config.", "vitest.config.", "playwright.config.", "cypress.config.")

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
        create_directories,
        write_files,
        edit_files
    ]