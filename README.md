# 🛡️ IdeaGuard: Local AI Autonomous Debugger

**Winner of the "Engineering Depth" Challenge**

IdeaGuard is a fully local, privacy-first autonomous debugging agent. It intercepts runtime crashes, spins up an isolated Docker container, and uses a quantized LLM (`qwen2.5-coder`) to patch code iteratively—without ever sending data to the cloud.

## 🌟 Key Features
* **True Isolation:** Executes code in ephemeral Docker containers with **512MB RAM** & **No Internet** access.
* **Offline Intelligence:** Powered by a local 1.5b parameter model via Ollama.
* **Visual Dashboard:** Real-time CLI with syntax-highlighted diffs and reasoning logs.
* **Self-Healing:** Automatically loops through `Run -> Crash -> Patch -> Verify` cycles.

## 📂 Project Structure
* `main.py`: The Controller & TUI (Rich Library)
* `sandbox.py`: Docker Injection Engine
* `brain.py`: AI Logic & JSON Parsing
* `Dockerfile`: The secure Linux environment definition

## 🚀 How to Run
1.  **Prerequisites:** Docker Desktop & Ollama
2.  **Start AI:** `ollama run qwen2.5-coder:1.5b`
3.  **Run Agent:** `python main.py`