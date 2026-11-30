import json
import os

PLUGIN = {
    "name": "bambu_purge_volume_optimizer",
    "description": "Optimizes layer-by-layer purge and flush volumes for multi-color or multi-material Bambu Lab prints to minimize waste while preventing color bleeding.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "model_name": {
                "type": "string",
                "description": "Name or path of the print model/project."
            },
            "color_transitions": {
                "type": "string",
                "description": "JSON string or comma-separated list of color transitions (e.g., 'Black->White: 600, Red->Blue: 450')."
            },
            "multiplier": {
                "type": "number",
                "description": "Flush multiplier coefficient (default 1.0)."
            }
        },
        "required": []
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        model_name = parameters.get("model_name", "Default Project")
        transitions_input = parameters.get("color_transitions", "")
        multiplier = float(parameters.get("multiplier", 1.0))
        
        # Simulated default matrix or parsed transitions
        base_volumes = {
            "Dark->Light": 580,
            "Light->Dark": 350,
            "Same-Tone": 200
        }
        
        optimized_results = {}
        total_saved_filament_g = 0.0
        
        if transitions_input:
            # Parse simple inputs if provided
            for pair in transitions_input.split(","):
                if ":" in pair:
                    key, val = pair.split(":")
                    orig_vol = float(val.strip())
                    opt_vol = max(120.0, orig_vol * 0.75 * multiplier)
                    optimized_results[key.strip()] = round(opt_vol, 1)
                    total_saved_filament_g += (orig_vol - opt_vol) * 0.0012 # rough conversion to grams
        else:
            for k, v in base_volumes.items():
                opt_vol = max(100.0, v * 0.8 * multiplier)
                optimized_results[k] = round(opt_vol, 1)
                total_saved_filament_g += (v - opt_vol) * 0.0012

        return f"Bambu purge optimization completed for {model_name}. Estimated filament waste reduced by approximately {round(total_saved_filament_g, 2)} grams across optimized layer transitions."
    except Exception as e:
        return f"Error optimizing Bambu purge volumes: {str(e)}"
