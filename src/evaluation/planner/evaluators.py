from states.planner_state import PlannerPlan
from agents.planner import validate_plan
from evaluation.planner.llm_judges import *


def structural_evaluator(inputs, outputs, reference_outputs=None):

    try:
        raw_plan = outputs["plan"]

        plan = PlannerPlan.model_validate(raw_plan)

        mandatory_fields = {
            "name" : plan.name,
            "description" : plan.description,
            "implementation" : plan.implementation,
        }

        for field, value in mandatory_fields.items():
            if not value or not value.strip():
                raise ValueError(f"{field} cannot be empty")
        
        if not plan.requirements:
            raise ValueError("Requirements cannot be empty")
        if not plan.features:
            raise ValueError("Features cannot be empty")
        if any(not item.strip() for item in plan.requirements):
            raise ValueError("Empty requirement found")
        if any(not item.strip() for item in plan.features):
            raise ValueError("Empty feature found")
        if not plan.tasks:
            raise ValueError("At least one task is required")
        
        for task in plan.tasks:
            if not task.task_id.startswith("T-"):
                raise ValueError(f"Invalid task ID found : {task.task_id}")
            if not task.description.strip():
                raise ValueError(f"Empty description in {task.task_id}")
            if not task.deliverables:
                raise ValueError(f"Missing delivarables in {task.task_id}")
            if any(not item.strip() for item in task.deliverables):
                raise ValueError(f"Empty deliverables in {task.task_id}")
        
        validate_plan(plan)

        return {
            "key" : "planner_structural",
            "score" : 1.0,
            "comment" : "Planner output is passed all structural validations."
        }
    
    except Exception as e:
        return {
            "key" : "planner_structural",
            "score" : 0.0,
            "comment" : f"Structural validation failed : {str(e)}"
        }


def relevance_evaluator(inputs, outputs, reference_outputs=None):

    user_query = inputs["query"]
    generated_plan = outputs["plan"]
    expected_criteria = reference_outputs["expected_criteria"]

    judge_input = f"""
        {RELEVANCE_PROMPT}

        USER REQUIREMENT:
        {user_query}

        GENERATED PLAN:
        {generated_plan}

        EXPECTED CRITERIA:
        {expected_criteria}
    """

    judgement = judge_model.invoke(judge_input)

    return {
        "key" : "planner_relevance",
        "score" : judgement.score,
        "comment" : judgement.reasoning
    }

def feasibility_evaluator(inputs, outputs, reference_outputs=None):

    user_query = inputs["query"]
    generated_plan = outputs["plan"]

    judge_input = f"""
    {FEASIBILITY_PROMPT}

    USER REQUIREMENT:
    {user_query}

    GENERATED PLAN:
    {generated_plan}
    """

    judgement = judge_model.invoke(judge_input)

    return {
        "key" : "planner_feasibility",
        "score" : judgement.score,
        "comment" : judgement.reasoning
    }


def logical_correctness_evaluator(inputs, outputs, reference_outputs=None):

    user_query = inputs["query"]
    generated_plan = outputs["plan"]

    expected_criteria = (
        reference_outputs.get("expected_criteria", [])
        if reference_outputs else []
    )

    judge_input = f"""
     {LOGICAL_CORRECTNESS_PROMPT}

    USER REQUIREMENT:
    {user_query}

    GENERATED PLAN:
    {generated_plan}

    EVALUATION CONTEXT:
    {expected_criteria}
    """

    judgement = judge_model.invoke(judge_input)

    return {
        "key" : "planner_logical_correctness",
        "score" : judgement.score,
        "comment" : judgement.reasoning
    }
