from schemas.project_registry import ProjectRecord
from project_manager.database import get_connection

def register_project(project : ProjectRecord):
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO projects(
            project_id,
            project_name,
            project_path,
            thread_id,
            status
            )
            VALUES(?, ?, ?, ?, ?)
        """,
        (
            project.project_id,
            project.project_name,
            project.project_path,
            project.thread_id,
            project.status
        )
    )



def get_project(project_id : str):
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT project_id, project_name, project_path, thread_id, status
            FROM projects
            WHERE project_id = ?
            """,
            (project_id,)
        ).fetchone()

    
    if row is None:
        return None
    
    return ProjectRecord(
        project_id=row[0],
        project_name=row[1],
        project_path=row[2],
        thread_id=row[3],
        status=row[4]
    )




def update_project_status(project_id : str, status : str):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE projects
            SET status = ?
            WHERE project_id = ?
            """,
            (status, project_id)
        )

        if cursor.rowcount == 0:
            raise ValueError(f"Project {project_id} not found.")
        
    

def update_project_path(project_id : str, project_path : str):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE projects
            SET project_path = ?
            WHERE project_id = ?
            """,
            (project_path, project_id)
        )

        if cursor.rowcount == 0:
            raise ValueError(f"Project {project_id} not found.")


def update_project_name(project_id : str, project_name : str):
    with get_connection() as conn:
        cursor = conn.execute(
            """
            UPDATE projects
            SET project_name = ?
            WHERE project_id = ?
            """,
            (project_name, project_id)
        )

        if cursor.rowcount == 0:
            raise ValueError(f"Project {project_id} not found.")



def list_projects():
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT project_id, project_name, project_path, thread_id, status
            FROM projects
            ORDER BY rowid DESC
            """
        ).fetchall()
    
    return [
        ProjectRecord(
            project_id=row[0],
            project_name=row[1],
            project_path=row[2],
            thread_id=row[3],
            status=row[4]
        )
        for row in rows
    ]