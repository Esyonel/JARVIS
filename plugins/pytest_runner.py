import subprocess
import re

PLUGIN = {
    "name": "pytest_runner",
    "description": "Runs the project's pytest test suite and summarizes failing tests with line numbers and tracebacks.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "path": {
                "type": "string",
                "description": "Optional path to directory or test file to run"
            }
        },
        "required": []
    }
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        test_path = parameters.get("path", ".")
        cmd = ["pytest", test_path, "--tb=short"]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        
        output = result.stdout + "\n" + result.stderr
        
        if result.returncode == 0:
            return "All tests passed successfully."
        
        # Extract failures
        failures = []
        lines = output.splitlines()
        current_failure = []
        capturing = False
        
        for line in lines:
            if line.startswith("FAILED ") or line.startswith("ERROR "):
                if current_failure:
                    failures.append("\n".join(current_failure))
                    current_failure = []
                capturing = True
            if capturing:
                current_failure.append(line)
                if "=== short test summary info ===" in line or line.startswith("FAILED ") and line != current_failure[0]:
                    # limit capture block
                    pass
                    
        if current_failure:
            failures.append("\n".join(current_failure))
            
        summary = f"Tests failed with exit code {result.returncode}. Found {len(failures)} failure groups." 
        if failures:
            summary += f" First failure detail: {failures[0][:300]}"
            
        return summary
    except Exception as e:
        return f"Failed to execute pytest runner: {str(e)}"
