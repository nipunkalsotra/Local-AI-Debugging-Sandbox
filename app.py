import streamlit as st
import os
import time
import difflib
from datetime import datetime

# Import your existing modules
import config
import sandbox
import brain

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="IdeaGuard: AI Debugger",
    page_icon="🛡️",
    layout="wide"
)

# --- CUSTOM CSS FOR "HACKER" VIBE ---
st.markdown("""
    <style>
    .stTextArea textarea {
        background-color: #1E1E1E;
        color: #D4D4D4;
        font-family: 'Courier New', monospace;
    }
    </style>
    """, unsafe_allow_html=True)

# --- HEADER ---
st.title("🛡️ IdeaGuard: Autonomous AI Debugger")
st.markdown("### Fully Local • Docker Sandboxed • Self-Healing")

# --- SIDEBAR SETTINGS ---
with st.sidebar:
    st.header("⚙️ Configuration")
    model_name = st.selectbox("AI Model", ["qwen2.5-coder:7b", "qwen2.5-coder:1.5b" ,"qwen2.5-coder:3b"])
    # Update config dynamically
    config.MODEL_NAME = model_name
    
    st.divider()
    st.info(f"**Sandbox Status:** Active\n\n**Memory Limit:** {config.MEMORY_LIMIT_MB}MB\n\n**Timeout:** {config.TIMEOUT_SECONDS}s")

# --- MAIN INTERFACE ---
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("🐛 Broken Code Input")
    
    # Default code example
    default_code = """def factorial(n):
    # Bug: Infinite recursion (no base case)
    return n * factorial(n - 1)

if __name__ == "__main__":
    print(factorial(5))"""
    
    # --- FIX START: WRAP IN FORM ---
    with st.form("input_form"):
        code_input = st.text_area("Paste your python code here:", value=default_code, height=300)
        
        # The button is now a "Submit" button linked to the text area
        run_btn = st.form_submit_button("🚀 Start Autonomous Repair", type="primary")
    # --- FIX END ---

with col2:
    st.subheader("🛠️ Repair Live Logs")
    log_container = st.container()

# --- THE LOGIC (REUSED FROM MAIN.PY) ---
if run_btn:
    # 1. Save input to a temporary file
    target_file = "temp_debug_target.py"
    with open(target_file, "w", encoding="utf-8") as f:
        f.write(code_input)

    # 2. Start the Loop
    with log_container:
        # Create a progress bar
        progress_bar = st.progress(0, text="Initializing Sandbox...")
        
        for iteration in range(1, config.MAX_RETRIES + 1):
            st.markdown(f"#### 🔄 Iteration {iteration}/{config.MAX_RETRIES}")
            
            # --- PHASE 1: EXECUTION ---
            with st.spinner(f"Running code in Docker Sandbox (Attempt {iteration})..."):
                result = sandbox.run_safe(target_file)
                time.sleep(0.5) # UX Pause

            # Check Success
            if result['success']:
                progress_bar.progress(100, text="Debugging Complete!")
                st.success(f"✅ Code Repaired Successfully in {iteration} iterations!")
                st.markdown("### 📝 Final Output:")
                st.code(result['output'])
                
                # Show the Final Code
                with open(target_file, "r", encoding="utf-8") as f:
                    final_code = f.read()
                st.markdown("### 💾 Repaired Source Code:")
                st.code(final_code, language="python")
                st.balloons()
                break
            
            # Show Error
            error_msg = result['error'].strip().split('\n')[-1]
            st.error(f"💥 Crash Detected: {error_msg}")
            with st.expander("View Full Stack Trace"):
                st.code(result['error'])

            # --- PHASE 2: AI ANALYSIS ---
            with st.spinner("🧠 AI is analyzing the crash..."):
                # Read current code for context
                with open(target_file, "r", encoding="utf-8") as f:
                    current_code = f.read()
                    
                ai_data = brain.query_ollama(current_code, result['error'], mode="fix")
                
                if not ai_data:
                    st.warning("⚠️ AI could not generate a fix. Retrying...")
                    continue

            # Display Reasoning
            reasoning = ai_data.get("reasoning", "No logic provided.")
            st.info(f"**AI Diagnosis:** {reasoning}")
            
            # --- PHASE 3: PATCHING ---
            new_code = ai_data.get("fixed_code", "")
            
            # Generate Diff
            diff = difflib.unified_diff(
                current_code.splitlines(), 
                new_code.splitlines(), 
                fromfile='Original', 
                tofile='Fixed', 
                lineterm=''
            )
            diff_text = "\n".join(list(diff))
            
            if diff_text:
                st.markdown("**Proposed Patch:**")
                st.code(diff_text, language="diff")
            
            # Apply Patch
            with open(target_file, "w", encoding="utf-8") as f:
                f.write(new_code)
            
            progress_bar.progress(int((iteration / config.MAX_RETRIES) * 90), text="Applying patch and rebooting sandbox...")
            st.divider()

        else: # If loop finishes without success
            st.error("💀 Repair Failed after max retries.")
            st.markdown("### 👨‍💻 Post-Mortem Analysis")
            with st.spinner("Generating manual advice..."):
                advice = brain.query_ollama(current_code, result['error'], mode="post-mortem")
                if advice:
                    st.markdown(advice.get("suggestions", "Check logic manually."))