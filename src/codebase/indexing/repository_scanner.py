from pathlib import Path

SUPPORTED_EXTENSIONS = {
    ".py": "python",
    ".java": "java",
    ".js": "javascript",
    ".jsx": "javascript",
    ".ts": "typescript",
    ".tsx": "tsx",
}

IGNORED_DIRECTORIES = {
    ".git",
    ".venv",
    "venv",
    "env",
    "__pycache__",
    "node_modules",
    "dist",
    "build",
    ".idea",
    ".vscode",
    ".pytest_cache",
    ".mypy_cache",
    ".next",
    "coverage",
}

IGNORED_FILES = {
    ".env",
    ".env.local",
    ".env.production",
}

IGNORED_EXTENSIONS = {
    ".pyc",
    ".pyo",
    ".so",
    ".dll",
    ".exe",
    ".class",
    ".jar",
    ".war",
    ".zip",
    ".pdf",
    ".png",
    ".jpg",
    ".jpeg",
    ".gif",
    ".ico",
    ".db",
    ".sqlite",
    ".lock",
}


def should_ignore(path : Path):
    if any(part in IGNORED_DIRECTORIES for part in path.parts):
        return True
    
    if path.name in IGNORED_FILES:
        return True

    if path.suffix.lower() in IGNORED_EXTENSIONS:
        return True
    
    return False


def scan_repository(project_path : str):
    root = Path(project_path).resolve()

    if not root.exists():
        raise FileNotFoundError(
            f"Repository not found : {root}"
        )
    
    if not root.is_dir():
        raise NotADirectoryError(
            f"Expected a directory : {root}"
        )
    
    discovered_files = []

    for path in root.rglob("*"):
        if not path.is_file():
            continue

        if should_ignore(path):
            continue

        language = SUPPORTED_EXTENSIONS.get(path.suffix.lower())

        if language is None:
            continue
            
        discovered_files.append({
            "absolute_path" : str(path),
            "relative_path" : path.relative_to(root).as_posix(),
            "language" : language,
            "extenstion" : path.suffix.lower()
        })
    
    return discovered_files


