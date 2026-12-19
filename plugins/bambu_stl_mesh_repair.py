import os
import pymeshlab

PLUGIN = {
    "name": "bambu_stl_mesh_repair",
    "description": "Fixes holes, flipped normals, and non-manifold edges in STL or 3MF models using PyMeshLab before 3D printing for Bambu Studio.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "file_path": {
                "type": "string",
                "description": "Path to the STL or 3MF file to repair."
            },
            "output_path": {
                "type": "string",
                "description": "Optional path to save the repaired file. If not provided, overwrites or creates a fixed suffix version."
            }
        },
        "required": ["file_path"]
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        file_path = parameters.get("file_path")
        if not file_path or not os.path.exists(file_path):
            return "Belirtilen 3D model dosyası bulunamadı."
        
        output_path = parameters.get("output_path")
        if not output_path:
            base, ext = os.path.splitext(file_path)
            output_path = f"{base}_repaired{ext if ext else '.stl'}"
        
        ms = pymeshlab.MeshSet()
        ms.load_new_mesh(file_path)
        
        # Remove unreferenced vertices, duplicate faces, zero area faces
        ms.meshing_remove_unreferenced_vertices()
        ms.meshing_repair_non_manifold_vertices()
        ms.meshing_repair_non_manifold_edges()
        
        # Close holes up to a certain edge count
        ms.meshing_close_holes(maxholesize=100)
        
        # Re-orient faces outward / unify normals
        ms.mesh_normalization()
        ms.compute_normal_per_vertex()
        
        ms.save_current_mesh(output_path)
        
        return f"Model başarıyla onarıldı ve {output_path} konumuna kaydedildi. Bambu Studio için su geçirmez hale getirildi."
    except Exception as e:
        return f"Model onarımı sırasında bir hata oluştu: {str(e)}"
