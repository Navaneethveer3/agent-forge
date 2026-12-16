from evaluation.developer.test_cases import TEST_CASES
from langsmith import evaluate
from evaluation.developer.execution_harness import run_developer_example
from evaluation.developer.evaluators import *


def run_structure_eval():

    for dataset_name, value in TEST_CASES.items():

        results = evaluate(
            run_developer_example,
            data=dataset_name,
            evaluators=[
                execution_structure_evaluator
            ],
            experiment_prefix="developer-agent-v5",
        )

        print(f"Evaluated : {dataset_name}")
        print(results)



if __name__=="__main__":
    run_structure_eval()