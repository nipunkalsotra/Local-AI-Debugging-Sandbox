import requests
import json
import config

def query_ollama(code, error_log, mode="fix"):
    """Talks to Ollama to get structured JSON logic."""
    
    if mode == "fix":
      # --- UPDATED PROMPT FOR 7B MODEL: CHAIN OF THOUGHT ---
        prompt = f"""
        You are a Senior Python Backend Engineer. Your job is to fix broken code and document the changes.
        
        ### CONTEXT
        1. BROKEN CODE:
        {code}
        
        2. CRASH ERROR:
        {error_log}
        
        ### INSTRUCTIONS
        Step 1: Analyze the crash to find the primary bug.
        Step 2: Read the rest of the code to find secondary bugs (logic errors, typos, syntax issues).
        Step 3: Fix the code completely.
        Step 4: Generate a specific changelog.
        
        ### OUTPUT FORMAT
        Return a single valid JSON object with this structure:
        {{
            "reasoning": "A detailed, line-by-line explanation of what you changed. Example: 'Fixed IndexError on line 5 by changing range. Corrected typo 'clls' to 'class' on line 1.'",
            "fixed_code": "The complete, working python code string."
        }}
        
        ### RULES
        - Do NOT simply say "Fixed errors." Be specific.
        - Do NOT hallucinate variables that don't exist.
        - The 'fixed_code' must be ready to run.
        """
    else: # Post-Mortem
        prompt = f"""
        We failed to fix this code.
        ERROR: {error_log}
        Suggest 3 checks. JSON: {{ "suggestions": "- Check 1...\\n- Check 2..." }}
        """

    payload = {
        "model": config.MODEL_NAME,
        "prompt": prompt,
        "format": "json",
        "stream": False,
        "options": {"temperature": 0.3, "num_ctx": 2048}
    }

    try:
        resp = requests.post(config.OLLAMA_URL, json=payload).json()
        data = json.loads(resp['response'])
        
        # Fail-safe: If AI returns empty code or same code, return None
        if mode == "fix" and (not data.get('fixed_code') or data.get('fixed_code') == code):
            return None
            
        return data
    except Exception as e:
        return None