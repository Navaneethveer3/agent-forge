from project_manager.registry import list_projects

def display_projects():
    projects = list_projects()

    if not projects:
        print("\nNo projects found.")
        return []

    print("\n========== AGENT FORGE PROJECTS ==========\n")

    for index, project in enumerate(projects, start=1):
        print(f"{index}. Project ID   : {project.project_id}")
        print(f"   Project Name : {project.project_name}")
        print(f"   Project Path : {project.project_path}")
        print(f"   Thread ID    : {project.thread_id}")
        print(f"   Status       : {project.status}\n")
    
    print("==========================================\n")

    return projects


def select_project():
    projects = display_projects()

    if not projects:
        return None
    
    try:
        choice = int(input("Select a project number : "))
    except ValueError:
        print("Please enter a valid number.")
        return None
    
    if choice < 1 or choice > len(projects):
        print("Invalid project selection.")
        return None
    
    return projects[choice-1]