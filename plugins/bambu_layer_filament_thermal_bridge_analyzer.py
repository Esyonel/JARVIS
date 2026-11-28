import os
import numpy as np
try:
    import trimesh
except ImportError:
    trimesh = None

PLUGIN = {
    "name": "bambu_layer_filament_thermal_bridge_analyzer",
    "description": "Simulates STL layer slicing using trimesh to report high-filament consumption layers and potential thermal bridge risks for Bambu Lab printers.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "stl_path": {
                "type": "string",
                "description": "Path to the STL model file for slicing and analysis."
            },
            "layer_height": {
                "type": "number",
                "description": "Layer height in mm (default 0.2)."
            },
            "filament_density": {
                "type": "number",
                "description": "Filament density in g/cm3 (default 1.24 for PLA)."
            },
            "filament_diameter": {
                "type": "number",
                "description": "Filament diameter in mm (default 1.75)."
            }
        },
        "required": ["stl_path"]
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        if trimesh is None:
            return "Trimesh library is not installed. Please install it to run layer filament and thermal bridge analysis."
        
        stl_path = parameters.get("stl_path")
        if not stl_path or not os.path.exists(stl_path):
            return f"STL file not found at path: {stl_path}"
        
        layer_height = float(parameters.get("layer_height", 0.2))
        filament_density = float(parameters.get("filament_density", 1.24))
        filament_diameter = float(parameters.get("filament_diameter", 1.75))
        
        mesh = trimesh.load(stl_path)
        if isinstance(mesh, trimesh.Scene):
            if len(mesh.geometry) > 0:
                mesh = next(iter(mesh.geometry.values()))
            else:
                return "The loaded scene contains no valid geometry."
        
        bounds = mesh.bounds
        z_min, z_max = bounds[0][2], bounds[1][2]
        z_levels = np.arange(z_min + layer_height, z_max, layer_height)
        
        if len(z_levels) == 0:
            return "Model height is too small for the given layer height."
        
        filament_area = np.pi * (filament_diameter / 2.0) ** 2
        total_filament_length = 0.0
        layer_lengths = []
        
        # Analyze layers and thermal bridge risks (overhangs / sparse connection layers)
        max_layer_length = 0.0
        max_layer_idx = 0
        
        for idx, z in enumerate(z_levels):
            try:
                section = mesh.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
                if section is not None:
                    path_2d, _ = section.to_planar()
                    length = path_2d.length
                else:
                    length = 0.0
            except Exception:
                length = 0.0
                
            layer_lengths.append((idx + 1, z, length))
            total_filament_length += length
            if length > max_layer_length:
                max_layer_length = length
                max_layer_idx = idx + 1
                
        filament_volume_cm3 = (total_filament_length * layer_height * 0.4) / 1000.0  # assuming approx 0.4mm extrusion width
        filament_weight_g = filament_volume_cm3 * filament_density
        
        # Identify thermal bridge / high risk risk surfaces
        # Check face normals pointing downwards or overhang areas
        normals = mesh.face_normals
        z_normals = normals[:, 2]
        overhang_faces = np.sum(z_normals < -0.7)
        overhang_ratio = float(overhang_faces) / float(len(normals)) if len(normals) > 0 else 0.0
        
        report = (
            f"Bambu Lab Analysis Complete. Total Layers: {len(z_levels)}. "
            f"Estimated Filament Usage: {filament_weight_g:.2f} grams ({total_filament_length/1000:.2f} meters). "
            f"Highest filament consumption on Layer {max_layer_idx} at Z={z_levels[max_layer_idx-1]:.2f}mm. "
            f"Overhang Risk Ratio: {overhang_ratio*100:.1f}%, indicating potential thermal bridge vulnerabilities."
        )
        return report
    except Exception as e:
        return f"An error occurred during filament and thermal bridge analysis: {str(e)}"
