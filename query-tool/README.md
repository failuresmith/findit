# English-to-Linux CLI Query Tool

### What it is
A local Python-based CLI tool that translates English sentences into optimized Linux search commands (`fd`, `rg`, `plocate`). It uses local LLMs via Ollama to intelligently map natural language to specific tool switches and flags.

### Why we have it
To bridge the gap between human intent and complex CLI tool syntax without leaving the terminal. By utilizing RAG (Retrieval-Augmented Generation) on local man pages, it ensures high precision and helps users learn powerful command-line options instantly.

### How to use it
1. Configure your LLM: `qt config`
2. Generate a command: `qt ask "find all JS files modified today"`
3. In the TUI, review the command, toggle YOLO mode with `Ctrl+Y` if desired, and press `Enter` to execute.
4. Navigate results and press `Enter` to open files with your system default application.
