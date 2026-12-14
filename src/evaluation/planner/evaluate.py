from langsmith import evaluate

from evaluation.planner.target_function import planner_target
from evaluation.planner.evaluators import structural_evaluator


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



if __name__=="__main__":
    run_structural_eval()