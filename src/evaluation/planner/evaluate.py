from langsmith import evaluate

from evaluation.planner.target_function import planner_target
from evaluation.planner.evaluators import *


DATASETS = [
    "planner-agent-test-v1",
    "planner-agent-test-v2",
    "planner-agent-test-v3",
    "planner-agent-test-v4",
    "planner-agent-test-v5"
]

def run_structural_eval():
    for dataset_name in DATASETS:    
        results = evaluate(
            planner_target,
            data=dataset_name,
            evaluators=[
                structural_evaluator
            ],
            experiment_prefix="planner-structural"
        )

        print(f"Evaluated : {dataset_name}")
        print(results)


def run_relevance_eval():

    for dataset_name in DATASETS:
        results = evaluate(
            planner_target,
            data=dataset_name,
            evaluators=[
                relevance_evaluator
            ],
            experiment_prefix="planner-relevance",
        )

        print(f"Evaluated : {dataset_name}")
        print(results)


def run_feasibility_eval():
    
    for dataset_name in DATASETS:
        results = evaluate(
            planner_target,
            data=dataset_name,
            evaluators=[
                feasibility_evaluator
            ],
            experiment_prefix="planner-feasibility",
        )

        print(f"Evaluated : {dataset_name}")
        print(results)


def run_logical_correctness_eval():

    for dataset_name in DATASETS:
        results = evaluate(
            planner_target,
            data=dataset_name,
            evaluators=[
                logical_correctness_evaluator
            ],
            experiment_prefix="planner-logical-correctness"
        )

        print(f"Evaluated : {dataset_name}")
        print(results)



if __name__=="__main__":
    run_logical_correctness_eval()