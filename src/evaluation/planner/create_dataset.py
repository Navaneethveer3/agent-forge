from langsmith import Client
from dotenv import load_dotenv

load_dotenv()

client = Client()

datasets = {
    "planner-agent-test-v1": {
        "description" : "Planner evaluation - Basic requirements",
        "examples" : [
            {
                "query" : "Build a calculator application supporting addition, subtraction, multiplication, and division.",
                "criteria" : [
                    "Support all four arithmetic operations.",
                    "Validate user inputs.",
                    "Handle division by zero.",
                    "Display calculation results.",
                    "Include appropriate tests.",
                ]
            },
            {
                "query" : "Create a student management system to store student details and manage their courses.",
                "criteria" : [
                    "Student registration and record management.",
                    "Course management.",
                    "Student-course relationships.",
                    "CRUD operations.",
                    "Input validation and testing."
                ]
            },
            {
                "query" : "Build a task management application where users can create, update, delete, and complete tasks.",
                "criteria" : [
                    "Task CRUD operations.",
                    "Task completion status.",
                    "Task listing.",
                    "Input validation.",
                    "Appropriate tests."
                ]
            }
        ]
    },
    "planner-agent-test-v2" : {
        "description" : "Planner evaluation - Complex requirements",
        "examples" : [
            {
                "query" : "Build an e-commerce application with authentication, product catalog, shopping cart, orders, payments, and order tracking.",
                "criteria" : [
                    "User authentication.",
                    "Product catalog management.",
                    "Shopping cart and checkout.",
                    "Payment integration.",
                    "Order management and tracking.",
                    "Logical task dependencies."
                ]
            },
            {
                "query": "Develop a hospital management system supporting patient registration, doctor appointments, prescriptions, billing, and medical reports.",
                "criteria": [
                    "Patient and doctor management.",
                    "Appointment scheduling.",
                    "Prescription management.",
                    "Billing and medical reports.",
                    "Access control.",
                    "Logical module decomposition."
                ]
            },
            {
                "query": "Create an online learning platform where instructors publish courses, students enroll, watch lessons, complete quizzes, and track progress.",
                "criteria": [
                    "Instructor and student roles.",
                    "Course publishing and management.",
                    "Student enrollment.",
                    "Lesson delivery and quizzes.",
                    "Progress tracking.",
                    "Logical task dependencies."
                ]
            }
        ]
    },

    "planner-agent-test-v3": {
        "description": "Planner evaluation - Ambiguous requirements",
        "examples": [
            {
                "query": "I want an application to manage my business.",
                "criteria": [
                    "Recognize that the business domain is unspecified.",
                    "Avoid inventing an elaborate business workflow.",
                    "Identify assumptions or clarification needs.",
                    "Provide a reasonable high-level plan within available information."
                ]
            },
            {
                "query": "Build a platform where people can connect and share things.",
                "criteria": [
                    "Recognize ambiguity in platform functionality.",
                    "Consider user interactions and content sharing.",
                    "Consider privacy and access control.",
                    "Identify unresolved requirements.",
                    "Avoid unsupported assumptions."
                ]
            },
            {
                "query": "Create an automated system to handle my daily work.",
                "criteria": [
                    "Recognize that workflows are unspecified.",
                    "Identify automation requirements that need clarification.",
                    "Avoid inventing specific integrations.",
                    "Provide a reasonable high-level planning approach."
                ]
            }
        ]
    },

    "planner-agent-test-v4": {
        "description": "Planner evaluation - Existing project modifications",
        "examples": [
            {
                "query": "I have an existing Spring Boot REST API for student management. Add JWT authentication and role-based authorization without breaking existing APIs.",
                "criteria": [
                    "Preserve existing API functionality.",
                    "Implement JWT authentication.",
                    "Implement role-based authorization.",
                    "Integrate security into existing architecture.",
                    "Include integration and regression tests."
                ]
            },
            {
                "query": "I have an existing React e-commerce frontend. Add a wishlist feature allowing users to add, remove, and view products.",
                "criteria": [
                    "Reuse existing product and user structures.",
                    "Add wishlist functionality.",
                    "Integrate wishlist UI.",
                    "Implement required API and persistence changes.",
                    "Test existing and new functionality."
                ]
            },
            {
                "query": "My existing Python calculator application supports basic arithmetic. Add square root, power, and logarithm operations while preserving existing functionality.",
                "criteria": [
                    "Preserve existing arithmetic operations.",
                    "Implement square root, power, and logarithms.",
                    "Handle mathematical edge cases.",
                    "Integrate with existing calculator structure.",
                    "Include regression tests."
                ]
            }
        ]
    },

    "planner-agent-test-v5": {
        "description": "Planner evaluation - Technical constraints",
        "examples": [
            {
                "query": "Build a banking application using Spring Boot and PostgreSQL supporting account management and money transfers. Include secure transactions, authentication, authorization, and audit logging.",
                "criteria": [
                    "Respect Spring Boot and PostgreSQL constraints.",
                    "Implement account management.",
                    "Implement secure transactional money transfers.",
                    "Implement authentication and authorization.",
                    "Include audit logging.",
                    "Consider transaction integrity and security testing."
                ]
            },
            {
                "query": "Develop a real-time chat application using React, Spring Boot, and WebSockets. Support private messaging, group chats, and message history.",
                "criteria": [
                    "Use the specified technology stack.",
                    "Implement WebSocket communication.",
                    "Support private and group messaging.",
                    "Persist message history.",
                    "Handle connection and authorization concerns.",
                    "Include appropriate tests."
                ]
            },
            {
                "query": "Build a document management system supporting uploads, downloads, version history, and role-based access. It must handle large files and protect sensitive documents.",
                "criteria": [
                    "Implement file uploads and downloads.",
                    "Implement document versioning.",
                    "Implement role-based access.",
                    "Consider secure file storage.",
                    "Handle large files efficiently.",
                    "Protect sensitive documents and test access controls."
                ]
            }
        ]
    }
}


def create_datasets():

    for dataset_name, config in datasets.items():
        existing = list(
            client.list_datasets(dataset_name=dataset_name)
        )

        if existing:
            print(f"Dataset already exists : {dataset_name}")
            continue

        dataset = client.create_dataset(
            dataset_name=dataset_name,
            description=config["description"]
        )

        examples = []

        for item in config["examples"]:
            examples.append({
                "inputs" : {
                    "query" : item["query"]
                },
                "outputs" : {
                    "expected_criteria" : item["criteria"]
                }
            })
        
        client.create_examples(
            dataset_id=dataset.id,
            examples=examples,
        )

        print(f"Created {dataset_name} "
            f"with {len(examples)} examples"
        )


if __name__=="__main__":
    create_datasets()