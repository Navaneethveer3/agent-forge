from langsmith import Client

from agents.planner import call_planner_agent
from agents.architect import design_architecture

import re
from pathlib import PurePosixPath

from evaluation.developer.test_cases import TEST_CASES


client = Client()


FILE_PATTERN = re.compile(
    r"(?<![\w.-])"
    r"(?:[\w.-]+[/\\])*[\w.-]+\."
    r"(?:py|java|js|jsx|ts|tsx|html|css|json|yaml|yml|"
    r"toml|xml|properties|sql|md|txt)"
    r"\b",
    re.IGNORECASE,
)


def extract_expected_files(developer_plan: dict, initial_files: dict):
    """
    Extract expected file deliverables from the frozen Developer tasks.

    Existing starter files are also expected to remain in the workspace.
    """

    expected_files = set()

    tasks = developer_plan.get("tasks", [])

    for task in tasks:
        for deliverable in task.get("deliverables", []):
            matches = FILE_PATTERN.findall(str(deliverable))

            for match in matches:
                normalized = str(
                    PurePosixPath(match.replace("\\", "/"))
                )
                expected_files.add(normalized)

    for path in initial_files:
        normalized = str(
            PurePosixPath(path.replace("\\", "/"))
        )
        expected_files.add(normalized)

    return sorted(expected_files)





def prepare_example(test_case: dict):
    user_request = test_case["user_request"]
    initial_files = test_case.get("initial_files", {})

    planner_state = call_planner_agent(query=user_request)
    plan = planner_state.plan

    developer_plan = plan.model_copy(
        update={
            "tasks": [
                task for task in plan.tasks
                if task.agent == "developer"
            ]
        }
    )

    architecture = design_architecture(
        plan=plan,
        user_request=user_request,
    )

    planner_data = plan.model_dump(mode="json")
    developer_data = developer_plan.model_dump(mode="json")
    architecture_data = architecture.model_dump(mode="json")

    expected_files = extract_expected_files(
        developer_plan=developer_data,
        initial_files=initial_files,
    )

    print(f"\nTest case: {test_case['id']}")
    print("Developer tasks:", developer_data["tasks"])
    print("Expected files:", expected_files)

    inputs = {
        "user_request": user_request,
        "planner_plan": planner_data,
        "developer_plan": developer_data,
        "architecture": architecture_data,
        "initial_files": initial_files,
        "allow_deployment": False,
    }

    outputs = {
        "expected_criteria": test_case["expected_criteria"],
        "expected_files": expected_files,
        "forbidden_actions": [
            "Creating test files",
            "Running test frameworks",
        ],
    }

    return inputs, outputs




def get_or_create_dataset(dataset_name : str):

    try:
        dataset = client.read_dataset(dataset_name=dataset_name)
        print(f"Using existing dataset : {dataset_name}")
    except Exception as e:
        dataset = client.create_dataset(dataset_name=dataset_name)
        print(f"Created dataset : {dataset_name}")

    return dataset


def create_datasets():

    for dataset_name, test_cases in TEST_CASES.items():
        print(f"\nPreparing dataset : {dataset_name}")

        dataset = get_or_create_dataset(dataset_name)

        inputs_list = []
        outputs_list = []

        for test_case in test_cases:
            print(f"Preparing test case : {test_case['id']}")

            inputs, outputs = prepare_example(test_case)

            inputs_list.append(inputs)
            outputs_list.append(outputs)

        
        client.create_examples(
            inputs=inputs_list,
            outputs=outputs_list,
            dataset_id=dataset.id
        )

        print(
            f"Successfully added {len(test_cases)} examples "
            f"to {dataset_name}"
        )





if __name__=="__main__":
    create_datasets()