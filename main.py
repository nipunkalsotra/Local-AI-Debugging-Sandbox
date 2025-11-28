import os
import time
import difflib
from datetime import datetime
from rich.console import Console
from rich.panel import Panel
from rich.syntax import Syntax
from rich.markdown import Markdown
from rich.progress import Progress, SpinnerColumn, TextColumn

# Import our custom modules
import config
import sandbox
import brain

console = Console()

def start_autonomous_repair(target_file):
    if not os.path.exists(target_file):
        console.print(f"[bold red]File {target_file} not found![/bold red]")
        return

    # Setup Session Logging (Fixed Folder)
    history_dir = "debug_logs"
    os.makedirs(history_dir, exist_ok=True)
    
    # We add a timestamp to the filenames instead of the folder name
    timestamp = datetime.now().strftime("%H%M%S")
    
    # Backup original code (Fixed Encoding)
    # --- FIX: Added encoding='utf-8' ---
    with open(target_file, 'r', encoding='utf-8') as f: 
        original_code = f.read()
    
    console.print(Panel.fit(f"[bold white]🛡️  Local AI Debugger v2.0 (Docker Edition)[/bold white]\nTarget: [cyan]{target_file}[/cyan]", style="blue"))

    # --- MAIN LOOP ---
    for iteration in range(1, config.MAX_RETRIES + 1):
        console.rule(f"[bold yellow]🔄 Iteration {iteration}/{config.MAX_RETRIES}[/bold yellow]")
        
        # 1. Archive Version (Fixed Encoding)
        # --- FIX: Added encoding='utf-8' ---
        with open(target_file, 'r', encoding='utf-8') as f: 
            current_code = f.read()
            
        # --- FIX: Added encoding='utf-8' ---
        with open(os.path.join(history_dir, f"v{iteration}.py"), 'w', encoding='utf-8') as f: 
            f.write(current_code)

        # 2. Run Sandbox
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
            progress.add_task(description="🚀 Executing in Docker Sandbox...", total=None)
            result = sandbox.run_safe(target_file)
            time.sleep(0.5)

        # 3. Check Result
        if result['success']:
            console.print(Panel(result['output'].strip(), title="[bold green]✅ EXECUTION SUCCESS[/bold green]", border_style="green"))
            console.print(f"[green]✨ Repaired in {iteration} iterations.[/green]")
            return

        # 4. Show Error
        error_msg = result['error'].strip().split('\n')[-1]
        console.print(f"[bold red]💥 Error Detected:[/bold red] {error_msg}")

        # 5. AI Analysis
        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
            progress.add_task(description="🧠 Neural Network Analyzing...", total=None)
            ai_data = brain.query_ollama(current_code, result['error'], mode="fix")
        
        if not ai_data:
            console.print("[red]⚠️  AI Connection Failed or Produced No Changes. Retrying...[/red]")
            continue

        # 6. UI Visualization
        reasoning = ai_data.get("reasoning", "No logic provided.")
        new_code = ai_data.get("fixed_code", "")
        
        console.print(Panel(Markdown(f"**Diagnosis:** {reasoning}"), border_style="magenta", title="🤖 AI Reasoning"))

        # 7. Diff Generation
        diff = difflib.unified_diff(
            current_code.splitlines(), new_code.splitlines(), 
            fromfile=f'v{iteration}', tofile=f'v{iteration+1}', lineterm=''
        )
        diff_text = "\n".join(list(diff))
        
        if diff_text:
            syntax = Syntax(diff_text, "diff", theme="monokai", line_numbers=True)
            console.print(Panel(syntax, title="📝 Patch Preview", border_style="cyan"))

        # 8. Apply Patch (Fixed Encoding)
        # --- FIX: Added encoding='utf-8' ---
        with open(target_file, 'w', encoding='utf-8') as f: 
            f.write(new_code)
        
        # 9. Audit Log (Fixed Encoding)
        # --- FIX: Added encoding='utf-8' ---
        with open(os.path.join(history_dir, "audit_log.txt"), "a", encoding='utf-8') as log:
            log.write(f"--- Iteration {iteration} ---\nError: {error_msg}\nReasoning: {reasoning}\nDiff:\n{diff_text}\n\n")

    # --- FAILURE HANDLER ---
    console.rule("[bold red]💀 Repair Failed[/bold red]")
    console.print("[yellow]Reverting file to original state...[/yellow]")
    
    # --- FIX: Added encoding='utf-8' ---
    with open(target_file, 'w', encoding='utf-8') as f: 
        f.write(original_code)
    
    with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"), transient=True) as progress:
        progress.add_task(description="🔍 Generating Post-Mortem...", total=None)
        final_advice = brain.query_ollama(current_code, result['error'], mode="post-mortem")
    
    if final_advice:
        console.print(Panel(Markdown(final_advice.get('suggestions', 'Check logic manually.')), title="👨‍💻 Human Intervention Required", border_style="red"))

if __name__ == "__main__":
    # Point this to your test file (recursion_bug.py, index_bug.py, logic_bug.py)
    start_autonomous_repair("test_bug.py")