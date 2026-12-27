from codebase.inspector import inspect_project

def build_project_context(project_path : str):
    inspection = inspect_project(project_path)

    return {
        "project_path" : inspection["root"],
        "project_structure" : {
            "directories" : inspection["directories"],
            "files" : inspection["files"],
        },
        "languages" : inspection["languages"],
        "configuration_files" : inspection["config_files"]
    }