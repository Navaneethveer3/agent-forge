from states.architect_state import ArchitectState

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