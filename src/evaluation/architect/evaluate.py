from langsmith import evaluate

from evaluation.architect.target_function import architect_target
from evaluation.architect.evaluators import *



DATASETS = [
    "architect-agent-test-v1",
    "architect-agent-test-v2",
    "architect-agent-test-v3",
    "architect-agent-test-v4",
    "architect-agent-test-v5"
]


def run_structural_eval():
    
    for dataset_name in DATASETS:
        
        results = evaluate(
            architect_target,
            data=dataset_name,
            evaluators=[
                structural_eval
            ],
            experiment_prefix="architect-structural"
        )

        print(f"Evaluated : {dataset_name}")
        print(results)


def run_relevance_eval():

    for dataset_name in DATASETS:

        results = evaluate(
            architect_target,
            data=dataset_name,
            evaluators=[
                relevance_eval
            ],
            experiment_prefix="architect-relevance"
        )

        print(f"Evaluated : {dataset_name}")
        print(results)



def run_technical_correctness_eval():

    for dataset_name in DATASETS:

        results = evaluate(
            architect_target,
            data=dataset_name,
            evaluators=[
                technical_correctness_eval
            ],
            experiment_prefix="architect-technical-correctness"
        )

        print(f"Evaluated : {dataset_name}")
        print(results)



def run_quality_eval():

    for dataset_name in DATASETS:

        results = evaluate(
            architect_target,
            data=dataset_name,
            evaluators=[
                quality_eval
            ],
            experiment_prefix="architect-quality"
        )

        print(f"Evaluated : {dataset_name}")
        print(results)




if __name__=="__main__":
    run_quality_eval()