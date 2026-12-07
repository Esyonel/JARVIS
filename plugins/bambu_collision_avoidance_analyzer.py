import math

PLUGIN = {
    "name": "bambu_collision_avoidance_analyzer",
    "description": "Analyzes multi-part 3D print layouts on a Bambu Lab build plate to ensure safe clearance distance and prevent part-to-part collisions during printing.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "parts": {
                "type": "string",
                "description": "JSON-formatted string or list of part bounding boxes or coordinates, e.g., [{'name': 'part1', 'x': 50, 'y': 50, 'radius': 25}, {'name': 'part2', 'x': 120, 'y': 50, 'radius': 30}]"
            },
            "min_clearance_mm": {
                "type": "number",
                "description": "Minimum required safety clearance between parts in millimeters (default is 5.0)."
            }
        },
        "required": []
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        import json
        parts_raw = parameters.get("parts", "[]")
        min_clearance = float(parameters.get("min_clearance_mm", 5.0))
        
        if isinstance(parts_raw, str):
            try:
                parts = json.loads(parts_raw)
            except Exception:
                parts = []
        elif isinstance(parts_raw, list):
            parts = parts_raw
        else:
            parts = []
            
        if not parts or len(parts) < 2:
            return "Bambu collision analysis complete. At least two parts are required to evaluate plate clearance. No collision risks detected with a single part."
            
        collisions = []
        for i in range(len(parts)):
            for j in range(i + 1, len(parts)):
                p1 = parts[i]
                p2 = parts[j]
                
                x1, y1 = float(p1.get("x", 0)), float(p1.get("y", 0))
                x2, y2 = float(p2.get("x", 0)), float(p2.get("y", 0))
                
                r1 = float(p1.get("radius", p1.get("width", 20) / 2.0))
                r2 = float(p2.get("radius", p2.get("width", 20) / 2.0))
                
                distance = math.sqrt((x2 - x1)**2 + (y2 - y1)**2)
                required_dist = r1 + r2 + min_clearance
                
                if distance < required_dist:
                    name1 = p1.get("name", f"Part {i+1}")
                    name2 = p2.get("name", f"Part {j+1}")
                    collisions.append(f"{name1} and {name2} (gap: {max(0.0, distance - r1 - r2):.1f}mm, required: {min_clearance}mm)")
                    
        if collisions:
            collision_str = ", ".join(collisions)
            return f"Warning! Potential collision or insufficient clearance detected on the Bambu plate between: {collision_str}. Please rearrange the parts to avoid printing failures."
        else:
            return f"Bambu collision analysis passed successfully. All {len(parts)} parts maintain a safe clearance greater than {min_clearance} millimeters."
            
    except Exception as e:
        return f"An error occurred during Bambu collision analysis: {str(e)}"
