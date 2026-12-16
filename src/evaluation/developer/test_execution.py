from evaluation.developer.test_cases import TEST_CASES
from evaluation.developer.create_dataset import prepare_example
from evaluation.developer.execution_harness import run_developer_example
from types import SimpleNamespace
from evaluation.developer.evaluators import (
    execution_structure_evaluator,
)



test_case = TEST_CASES["developer-agent-test-v1"][0]


inputs, outputs = prepare_example(test_case)

result = run_developer_example(inputs)


print("Execution status:", result["execution_status"])
print("Final response:", result["final_response"])
print("Tool calls:", result["tool_calls"])
print("Tool results:", result["tool_results"])
print("Generated files:", list(result["generated_files"].keys()))
print("Error:", result["error"])


run = SimpleNamespace(outputs=result)
example = SimpleNamespace(outputs=outputs)

evaluation_result = execution_structure_evaluator(
    run,
    example,
)

print("\nSTRUCTURAL EVALUATION:")
print(evaluation_result)
print("\nEXPECTED FILES:")
print(outputs["expected_files"])

print("\nARCHITECTURE:")
print(inputs["architecture"])

print("\nPLANNER DEVELOPER TASKS:")
print(inputs["developer_plan"])