from evaluation.developer.test_cases import TEST_CASES
from langsmith import evaluate
from evaluation.developer.execution_harness import run_developer_example
from evaluation.developer.evaluators import *


DATASETS = [dataset_name for dataset_name, value in TEST_CASES.items()]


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



def run_fulfillment_eval():

    for dataset_name in DATASETS:

        results = evaluate(
            run_developer_example,
            data=dataset_name,
            evaluators=[
                requirement_fulfillment_evaluator,
            ],
            experiment_prefix="requirement-fulfillment"
        )

        print(f"Evaluated : {dataset_name}")
        print(results)



def run_tool_usage_eval():

    for dataset_name in DATASETS:

        results = evaluate(
            run_developer_example,
            data=dataset_name,
            evaluators=[
                tool_usage_evaluator
            ],
            experiment_prefix="tool-usage"
        )

        print(f"Evaluated : {dataset_name}")
        print(results)





if __name__=="__main__":
    run_tool_usage_eval()