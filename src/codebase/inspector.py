import os
from pathlib import Path

IGNORED_DIRS = {
    ".git",
    ".venv",
    "venv",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    ".idea",
    ".vscode",
    ".next",
    "large_tool_results",
}

IGNORED_FILES = {
    ".env",
    ".env.local",
}

LANGUAGE_EXTENSIONS = {
    ".py": "Python",
    ".java": "Java",
    ".js": "JavaScript",
    ".jsx": "JavaScript",
    ".ts": "TypeScript",
    ".tsx": "TypeScript",
    ".cpp": "C++",
    ".c": "C",
    ".cs": "C#",
    ".go": "Go",
    ".rs": "Rust",
    ".php": "PHP",
}

CONFIG_FILES = {
    "requirements.txt",
    "pyproject.toml",
    "package.json",
    "pom.xml",
    "build.gradle",
    "cargo.toml",
    "go.mod",
    "dockerfile",
    "docker-compose.yml",
}


def inspect_project(project_path : str, max_files : int = 200, max_dirs : int = 100):
    root = Path(project_path).resolve()

    if not root.exists():
        raise FileNotFoundError(f"Project directory not found : {root}")

    if not root.is_dir():
        raise NotADirectoryError(f"Not a directory : {root}")

    files = []
    directories = []
    languages = set()
    config_files = []

    for current_dir, dirs, filenames in os.walk(root):
        current_path = Path(current_dir)
        dirs[:] = sorted(d for d in dirs if d.lower() not in IGNORED_DIRS)

        for d in dirs:
            if len(directories) < max_dirs:
                directories.append(str((current_path / d).relative_to(root)))

        for filename in sorted(filenames):
            if filename.lower() in IGNORED_FILES:
                continue

            file_path = current_path / filename
            rel_str = str(file_path.relative_to(root))

            if len(files) < max_files:
                files.append(rel_str)

            language = LANGUAGE_EXTENSIONS.get(file_path.suffix.lower())
            if language:
                languages.add(language)

            if filename.lower() in CONFIG_FILES:
                config_files.append(rel_str)

    return {
        "root" : str(root),
        "directories" : directories,
        "files" : files,
        "languages" : sorted(languages),
        "config_files" : config_files,
    }