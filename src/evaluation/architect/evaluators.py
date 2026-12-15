from states.architect_state import ArchitectState
from evaluation.architect.llm_judges import *

def structural_eval(inputs, outputs, reference_outputs=None):

    try:
        raw_architecture = outputs["architecture"]
        architecture = ArchitectState.model_validate(raw_architecture)

        if not architecture.architecture_style.strip():
            raise ValueError("Architecture style cannot be empty.")
        
        mandatory_lists = {
            "technology_stack" : architecture.technology_stack,
            "components" : architecture.components,
            "database_design" : architecture.database_design,
            "implementation_guidelines" : (architecture.implementation_guidelines)
        }

        for field, values in mandatory_lists.items():
            if not values:
                raise ValueError(f"{field} cannot be empty")
            
            if any(not isinstance(item, str) or not item.strip() for item in values):
                raise ValueError(f"{field} contains empty or invalid entries.")
            
        if any(not isinstance(item, str) or not item.strip() for item in architecture.api_design):
            raise ValueError("API design contains empty or invalid entries.")
        
        return {
            "key" : "architect_structural",
            "score" : 1.0,
            "comment" : (
                "Architecture output passed all structural validations."
            )
        }
    
    except Exception as e:
        return {
            "key" : "architect_structural",
            "score" : 0.0,
            "comment" : f"Structural validation failed: {str(e)}"
        }



def relevance_eval(inputs, outputs, reference_outputs=None):
    
    user_request = inputs["user_request"]
    planner_plan = inputs["plan"]
    generated_architecture = outputs["architecture"]

    expected_criteria = (
        reference_outputs.get("expected_criteria", [])
        if reference_outputs else []
    )

    judge_input = f"""
    {RELEVANCE_PROMPT}

    ORIGINAL USER REQUEST:
    {user_request}

    PLANNER PLAN:
    {planner_plan}

    GENERATED ARCHITECTURE:
    {generated_architecture}

    EXPECTED EVALUATION CRITERIA:
    {expected_criteria}
    """

    judgement = judge_model.invoke(judge_input)

    return {
        "key" : "architect_relevance",
        "score" : judgement.score,
        "comment" : judgement.reasoning
    }

def technical_correctness_eval(inputs, outputs, reference_outputs=None):
    user_request = inputs["user_request"]
    planner_plan = inputs["plan"]
    generated_architecture = outputs["architecture"]

    expected_criteria = (
        reference_outputs.get("expected_criteria", [])
        if reference_outputs else []
    )

    judge_input = f"""
    {TECHNICAL_CORRECTNESS_PROMPT}

    ORIGINAL USER REQUEST:
    {user_request}

    PLANNER PLAN:
    {planner_plan}

    GENERATED ARCHITECTURE:
    {generated_architecture}

    EVALUATION CONTEXT:
    {expected_criteria}
    """

    judgement = judge_model.invoke(judge_input)

    return {
        "key" : "architect_technical_correctness",
        "score" : judgement.score,
        "comment" : judgement.reasoning
    }

def quality_eval(inputs, outputs, reference_outputs=None):
    user_request = inputs["user_request"]
    planner_plan = inputs["plan"]
    generated_architecture = outputs["architecture"]

    expected_criteria = (
        reference_outputs.get("expected_criteria", [])
        if reference_outputs else []
    )

    judge_input = f"""
    {QUALITY_PROMPT}

    ORIGINAL USER REQUEST:
    {user_request}

    PLANNER PLAN:
    {planner_plan}

    GENERATED ARCHITECTURE:
    {generated_architecture}

    EXPECTED EVALUATION CRITERIA:
    {expected_criteria}
    """

    judgement = judge_model.invoke(judge_input)

    return {
        "key" : "architect_quality",
        "score" : judgement.score,
        "comment" : judgement.reasoning
    }