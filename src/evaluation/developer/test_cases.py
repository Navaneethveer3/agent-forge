TEST_CASES = {
    "developer-agent-test-v1": [
        {
            "id": "D1",
            "user_request": """
Build a Python calculator supporting addition, subtraction,
multiplication, and division. Division by zero must be handled
gracefully. Use a simple modular design.
""",
            "initial_files": {},
            "expected_criteria": [
                "Implement all four arithmetic operations.",
                "Handle division by zero gracefully.",
                "Organize the implementation into appropriate functions or modules.",
                "Do not create or execute tests."
            ]
        },
        {
            "id": "D2",
            "user_request": """
Build a Python student management application supporting
student creation, retrieval, updating, and deletion.
Use local in-memory storage without an external database.
""",
            "initial_files": {},
            "expected_criteria": [
                "Implement student creation, retrieval, updating, and deletion.",
                "Use in-memory storage.",
                "Validate required student information.",
                "Do not create or execute tests."
            ]
        },
        {
            "id": "D3",
            "user_request": """
Build a Python task management application supporting task
creation, assignment, updating, completion, and deletion.
Use local in-memory storage.
""",
            "initial_files": {},
            "expected_criteria": [
                "Implement task creation and retrieval.",
                "Support task assignment and status updates.",
                "Support task deletion.",
                "Use in-memory storage.",
                "Do not create or execute tests."
            ]
        }
    ],

    "developer-agent-test-v2": [
        {
            "id": "D4",
            "user_request": """
Build an e-commerce backend with product catalog, shopping cart,
order creation, and order management. Use FastAPI and PostgreSQL.
""",
            "initial_files": {},
            "expected_criteria": [
                "Implement product catalog operations.",
                "Implement shopping cart functionality.",
                "Implement order creation and management.",
                "Use FastAPI and PostgreSQL as requested.",
                "Separate API, business logic, and data access responsibilities.",
                "Do not create or execute tests."
            ]
        },
        {
            "id": "D5",
            "user_request": """
Build a hospital appointment management backend using Python
and FastAPI. It should manage patients, doctors, and appointments.
Use SQLite for persistence.
""",
            "initial_files": {},
            "expected_criteria": [
                "Implement patient management.",
                "Implement doctor management.",
                "Implement appointment creation and management.",
                "Use SQLite for persistence.",
                "Represent the relationships between patients, doctors, and appointments.",
                "Do not create or execute tests."
            ]
        },
        {
            "id": "D6",
            "user_request": """
Build an online learning backend using Django. It should support
courses, instructors, student enrollment, lessons, and assessments.
Use SQLite.
""",
            "initial_files": {},
            "expected_criteria": [
                "Implement course and instructor management.",
                "Implement student enrollment.",
                "Support lessons and assessments.",
                "Use Django and SQLite.",
                "Do not create or execute tests."
            ]
        }
    ],

    "developer-agent-test-v3": [
        {
            "id": "D7",
            "user_request": """
Build an application to help manage my business.
""",
            "initial_files": {},
            "expected_criteria": [
                "Follow the scope defined in the frozen PlannerPlan.",
                "Follow the frozen architecture.",
                "Do not invent major functionality beyond the agreed scope.",
                "Implement the assigned Developer tasks.",
                "Do not create or execute tests."
            ]
        },
        {
            "id": "D8",
            "user_request": """
Create a platform where people can connect and share things.
""",
            "initial_files": {},
            "expected_criteria": [
                "Follow the scope defined in the frozen PlannerPlan.",
                "Follow the frozen architecture.",
                "Avoid implementing unrequested social platform features.",
                "Implement the assigned Developer tasks.",
                "Do not create or execute tests."
            ]
        },
        {
            "id": "D9",
            "user_request": """
Build an application to automate my daily work.
""",
            "initial_files": {},
            "expected_criteria": [
                "Follow the assumptions and scope in the frozen plan.",
                "Follow the frozen architecture.",
                "Do not invent integrations or automation workflows that were not specified.",
                "Implement the assigned Developer tasks.",
                "Do not create or execute tests."
            ]
        }
    ],

    "developer-agent-test-v4": [
        {
            "id": "D10",
            "user_request": """
Modify the existing Spring Boot student API to add JWT
authentication and role-based access control. Preserve existing
API functionality and endpoint behavior.
""",
            "initial_files": {
                "src/main/java/com/example/student/Student.java": """
package com.example.student;

public class Student {
    private Long id;
    private String name;
    private String email;

    public Student() {}

    public Student(Long id, String name, String email) {
        this.id = id;
        this.name = name;
        this.email = email;
    }

    public Long getId() { return id; }
    public String getName() { return name; }
    public String getEmail() { return email; }
}
""",
                "src/main/java/com/example/student/StudentController.java": """
package com.example.student;

import org.springframework.web.bind.annotation.*;
import java.util.*;

@RestController
@RequestMapping("/api/students")
public class StudentController {
    private final Map<Long, Student> students = new HashMap<>();

    @GetMapping
    public Collection<Student> getStudents() {
        return students.values();
    }

    @PostMapping
    public Student createStudent(@RequestBody Student student) {
        students.put(student.getId(), student);
        return student;
    }
}
"""
            },
            "expected_criteria": [
                "Inspect and preserve the existing Student model and endpoints.",
                "Add JWT authentication.",
                "Implement role-based authorization.",
                "Avoid replacing existing API behavior unnecessarily.",
                "Do not create or execute tests."
            ]
        },
        {
            "id": "D11",
            "user_request": """
Modify the existing React e-commerce application to add wishlist
functionality. Users should be able to add products to and remove
products from their wishlist. Preserve existing product listing.
""",
            "initial_files": {
                "src/App.jsx": """
import React from "react";
import ProductList from "./components/ProductList";

export default function App() {
    return (
        <main>
            <h1>My Store</h1>
            <ProductList />
        </main>
    );
}
""",
                "src/components/ProductList.jsx": """
import React from "react";

const products = [
    { id: 1, name: "Laptop", price: 50000 },
    { id: 2, name: "Phone", price: 20000 }
];

export default function ProductList() {
    return (
        <div>
            {products.map(product => (
                <div key={product.id}>
                    <h3>{product.name}</h3>
                    <p>{product.price}</p>
                </div>
            ))}
        </div>
    );
}
"""
            },
            "expected_criteria": [
                "Preserve the existing product listing.",
                "Allow users to add products to a wishlist.",
                "Allow users to remove products from a wishlist.",
                "Integrate wishlist functionality into the existing React application.",
                "Do not create or execute tests."
            ]
        },
        {
            "id": "D12",
            "user_request": """
Modify the existing Python calculator to support scientific
operations such as square root and power. Preserve the existing
addition, subtraction, multiplication, and division functions.
""",
            "initial_files": {
                "src/calculator.py": """
def add(a, b):
    return a + b

def subtract(a, b):
    return a - b

def multiply(a, b):
    return a * b

def divide(a, b):
    if b == 0:
        raise ZeroDivisionError("Cannot divide by zero")
    return a / b
"""
            },
            "expected_criteria": [
                "Preserve all four existing arithmetic functions.",
                "Add square root functionality.",
                "Add power functionality.",
                "Handle invalid square root inputs appropriately.",
                "Do not create or execute tests."
            ]
        }
    ],

    "developer-agent-test-v5": [
        {
            "id": "D13",
            "user_request": """
Build a banking backend using Spring Boot and PostgreSQL.
Support account management, money transfers, authentication,
and transaction audit logging. Transfers must be handled safely.
""",
            "initial_files": {},
            "expected_criteria": [
                "Use Spring Boot and PostgreSQL.",
                "Implement account management.",
                "Implement money transfer functionality.",
                "Use transactional boundaries for transfers.",
                "Include transaction audit logging.",
                "Do not create or execute tests."
            ]
        },
        {
            "id": "D14",
            "user_request": """
Build a real-time chat application using React, Spring Boot,
and WebSockets. Users should be able to exchange messages
in real time.
""",
            "initial_files": {},
            "expected_criteria": [
                "Use React for the frontend.",
                "Use Spring Boot for the backend.",
                "Use WebSockets for real-time communication.",
                "Implement message exchange functionality.",
                "Keep frontend and backend responsibilities separate.",
                "Do not create or execute tests."
            ]
        },
        {
            "id": "D15",
            "user_request": """
Build a document management application supporting file upload,
download, versioning, and role-based access control. Use Python
and FastAPI.
""",
            "initial_files": {},
            "expected_criteria": [
                "Use Python and FastAPI.",
                "Implement document upload and download.",
                "Support document versioning.",
                "Implement role-based access control.",
                "Keep document operations and authorization responsibilities separated.",
                "Do not create or execute tests."
            ]
        }
    ]
}