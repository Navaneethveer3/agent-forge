from langsmith import Client
from dotenv import load_dotenv
from agents.planner import call_planner_agent

load_dotenv()

client = Client()

datasets = {
    "architect-agent-test-v1": [
        {
            "user_request": (
                "Build a calculator application supporting addition, "
                "subtraction, multiplication, division, input validation, "
                "and division-by-zero error handling."
            ),
            "expected_criteria": [
                "Architecture should support the four arithmetic operations.",
                "Components should separate calculation logic from user interaction.",
                "Input validation and error handling should be considered.",
                "Database storage should not be introduced unnecessarily.",
                "Implementation guidelines should be clear for the developer."
            ]
        },
        {
            "user_request": (
                "Build a student management system to manage students, "
                "courses, enrollments, and student information."
            ),
            "expected_criteria": [
                "Architecture should support student and course management.",
                "Database design should represent students and courses.",
                "Enrollment relationships should be modeled appropriately.",
                "Components should separate student and course responsibilities.",
                "APIs should support relevant CRUD operations."
            ]
        },
        {
            "user_request": (
                "Build a task management application supporting task "
                "creation, updates, deletion, assignment, and completion tracking."
            ),
            "expected_criteria": [
                "Architecture should support task lifecycle operations.",
                "Task assignment and completion status should be represented.",
                "Components should separate task management responsibilities.",
                "Database design should support task records and their relevant attributes.",
                "APIs should support task creation, updates, deletion, and retrieval."
            ]
        }
    ],

    "architect-agent-test-v2": [
        {
            "user_request": (
                "Build an e-commerce platform with product catalog, "
                "shopping cart, orders, payments, user accounts, and "
                "administrative product management."
            ),
            "expected_criteria": [
                "Architecture should separate catalog, cart, order, payment, and user responsibilities.",
                "Database design should represent products, users, carts, and orders.",
                "Payment processing should be designed with appropriate security considerations.",
                "APIs should support the major e-commerce workflows.",
                "The architecture should support maintainable feature expansion."
            ]
        },
        {
            "user_request": (
                "Build a hospital management system supporting patients, "
                "doctors, appointments, medical records, and administrative operations."
            ),
            "expected_criteria": [
                "Architecture should separate patient, doctor, appointment, and medical record responsibilities.",
                "Database design should represent patient and doctor information.",
                "Appointment relationships and scheduling should be considered.",
                "Medical records should have appropriate access and security considerations.",
                "APIs should support the major hospital management operations."
            ]
        },
        {
            "user_request": (
                "Build an online learning platform with courses, instructors, "
                "student enrollment, lessons, assessments, and progress tracking."
            ),
            "expected_criteria": [
                "Architecture should separate course, instructor, student, and learning responsibilities.",
                "Database design should represent courses, lessons, enrollment, and progress.",
                "Relationships between students and courses should be modeled.",
                "APIs should support course discovery, enrollment, and learning activities.",
                "Implementation guidelines should address modularity and maintainability."
            ]
        }
    ],

    "architect-agent-test-v3": [
        {
            "user_request": (
                "Build an application to help manage my business."
            ),
            "expected_criteria": [
                "Architect should recognize that business requirements are underspecified.",
                "Architect should avoid inventing a specific business domain without justification.",
                "Reasonable assumptions should be identified where necessary.",
                "Architecture should remain preliminary and adaptable.",
                "Important missing information should be highlighted through implementation guidelines."
            ]
        },
        {
            "user_request": (
                "Build a platform where people can connect and share things."
            ),
            "expected_criteria": [
                "Architect should recognize ambiguity around what users share and how they connect.",
                "Should avoid assuming an unsupported social networking feature set.",
                "Should make reasonable and clearly bounded architectural assumptions.",
                "Components should reflect only justified core capabilities.",
                "Architecture should be adaptable to clarified requirements."
            ]
        },
        {
            "user_request": (
                "Build an application to automate my daily work."
            ),
            "expected_criteria": [
                "Architect should recognize that the actual workflows are unspecified.",
                "Should avoid inventing specific automation integrations without justification.",
                "Should identify assumptions and missing workflow information.",
                "Should propose a flexible preliminary architecture.",
                "Implementation guidelines should identify what needs clarification."
            ]
        }
    ],

    "architect-agent-test-v4": [
        {
            "user_request": (
                "Modify an existing Spring Boot student management API "
                "to support JWT authentication and role-based access "
                "control without breaking existing APIs."
            ),
            "expected_criteria": [
                "Architecture should preserve the existing Spring Boot technology.",
                "Should introduce JWT authentication and role-based authorization appropriately.",
                "Should account for existing API compatibility.",
                "Should consider security responsibilities and access control.",
                "Should avoid unnecessarily redesigning the existing application."
            ]
        },
        {
            "user_request": (
                "Add a wishlist feature to an existing React-based "
                "e-commerce application."
            ),
            "expected_criteria": [
                "Architecture should preserve the existing React application.",
                "Should introduce wishlist functionality without redesigning unrelated modules.",
                "Should consider wishlist data and its relationship with users and products.",
                "Should define appropriate API interactions if a backend is present in the plan.",
                "Implementation guidelines should explain integration with existing components."
            ]
        },
        {
            "user_request": (
                "Extend an existing Python calculator application to "
                "support scientific operations while preserving existing "
                "arithmetic functionality."
            ),
            "expected_criteria": [
                "Architecture should preserve the existing Python application.",
                "Should extend calculation responsibilities to support scientific operations.",
                "Should preserve existing arithmetic behavior.",
                "Should avoid unnecessary database or distributed infrastructure.",
                "Implementation guidelines should consider backward compatibility."
            ]
        }
    ],

    "architect-agent-test-v5": [
        {
            "user_request": (
                "Build a banking application using Spring Boot and "
                "PostgreSQL, supporting secure transactions, "
                "authentication, and audit logging."
            ),
            "expected_criteria": [
                "Must respect Spring Boot and PostgreSQL.",
                "Should separate authentication, account, transaction, and audit responsibilities.",
                "Database design should support accounts and financial transactions.",
                "Should consider transaction integrity and consistency.",
                "Security and auditability should be reflected in the architecture."
            ]
        },
        {
            "user_request": (
                "Build a real-time chat application using React, "
                "Spring Boot, and WebSockets."
            ),
            "expected_criteria": [
                "Must respect React, Spring Boot, and WebSockets.",
                "Should separate frontend, messaging, and connection management responsibilities.",
                "Should explain how real-time communication is handled.",
                "Database design should support relevant users and message records.",
                "Should consider connection lifecycle and message delivery."
            ]
        },
        {
            "user_request": (
                "Build a document management application supporting "
                "uploads, downloads, versioning, role-based access, "
                "and large files."
            ),
            "expected_criteria": [
                "Architecture should support document uploads and downloads.",
                "Should represent documents and their version history.",
                "Should provide a suitable role-based access design.",
                "Should consider efficient handling of large files.",
                "Should separate document metadata, file storage, and access control responsibilities."
            ]
        }
    ]
}


def create_architect_datasets():
    for dataset_name, test_cases in datasets.items():
        if client.has_dataset(dataset_name=dataset_name):
            print(f"Dataset already exists: {dataset_name}")
            continue
        
        dataset = client.create_dataset(
            dataset_name=dataset_name,
            description=(
                "Architect Agent evaluation dataset containing"
                "user requirements, PlannerPlan snapshots, "
                "and expected architecture evaluation criteria."
            )
        )

        examples = []

        for index, test_case in enumerate(test_cases, start=1):
            user_request = test_case["user_request"]
            print(
                f"\nGenerating PlannerPlan for "
                f"{dataset_name} - Test Case {index}"
            )

            planner_state = call_planner_agent(user_request)

            plan = planner_state.plan

            if plan is None:
                raise ValueError(f"Planner returned no plan for {user_request}")
            
            examples.append({
                "inputs" : {
                    "user_request" : user_request,
                    "plan" : plan.model_dump(mode="json")
                },
                "outputs" : {
                    "expected_criteria" : test_case["expected_criteria"]
                }
            })
        
        client.create_examples(
            dataset_id=dataset.id,
            examples=examples
        )

        print(
            f"Created {dataset_name} "
            f"with {len(examples)} examples."
        )



if __name__=="__main__":
    create_architect_datasets()
