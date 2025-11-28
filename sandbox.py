import subprocess
import os
import config

def run_safe(file_path):
    """
    Orchestrates the Docker Compose Lifecycle:
    UP (Start) -> CP (Inject) -> EXEC (Run) -> DOWN (Destroy)
    """
    
    # 1. READ CODE
    if not os.path.exists(file_path):
        return {"success": False, "error": "File not found", "code": -1}

    # We need to write the code to a temporary file locally first? 
    # No, we will copy the existing target file directly.

    try:
        # --- PHASE 1: COMPOSE UP (Start the empty sandbox) ---
        # -d: Detached mode (background)
        # --force-recreate: Ensures a fresh container every time
        subprocess.run(
            ["docker", "compose", "up", "-d", "--force-recreate"], 
            check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )

        # --- PHASE 2: INJECT CODE (Copy file in) ---
        # We copy the broken file into the container as 'run_me.py'
        subprocess.run(
            ["docker", "cp", file_path, "debug_box:/app/run_me.py"], 
            check=True
        )

        # --- PHASE 3: EXECUTE (Run the code) ---
        # docker compose exec runs a command inside the running service
        run_cmd = ["docker", "compose", "exec", "-T", "sandbox", "python", "/app/run_me.py"]
        
        # We start the timer here
        result = subprocess.run(
            run_cmd,
            capture_output=True,
            text=True,
            encoding='utf-8',
            timeout=config.TIMEOUT_SECONDS
        )
        
        output = result.stdout
        error = result.stderr
        exit_code = result.returncode

    except subprocess.TimeoutExpired:
        return {
            "success": False, 
            "output": "", 
            "error": "❌ CRITICAL: Execution Timed Out (Infinite Loop Detected)", 
            "code": -1
        }
    except Exception as e:
        return {
            "success": False, 
            "output": "", 
            "error": f"❌ Infrastructure Error: {str(e)}", 
            "code": -1
        }
    
    finally:
        # --- PHASE 4: COMPOSE DOWN (Cleanup) ---
        # This destroys the container and network completely
        subprocess.run(
            ["docker", "compose", "down"], 
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
        )

    return {
        "success": exit_code == 0,
        "output": output,
        "error": error,
        "code": exit_code
    }