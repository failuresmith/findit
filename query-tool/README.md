# English-to-Linux CLI Query Tool (`qt`)

### What it is
`qt` (Query Tool) is a CLI utility that converts English prompts into optimized Linux commands like `fd`, `rg`, and `plocate`.
It leverages local LLMs via Ollama and validates flags against local manual pages using a RAG-based approach.
The tool provides an interactive TUI to review, edit, and execute the generated commands safely.

### Why we have it
It bridges the gap between natural language intent and complex command-line syntax.
By using local models and man pages, it remains private, offline, and highly accurate.
It helps users discover powerful tool features through an interactive, focus-driven interface.

### How to Install
1. Ensure `uv`, `fd-find`, `ripgrep`, and `plocate` are installed on your Linux system.
2. Clone this repository and navigate to the project root.
3. Create a virtual environment and install dependencies: `uv sync`.
4. Install the tool in your environment: `pip install -e .`.

### How to use it
1. **Configure**: Run `qt config` to select your local Ollama model.
2. **Ask**: Run `qt ask "your search prompt"` to generate a command from English.
3. **Interact**: Review the command in the TUI; press `Enter` to execute or `Ctrl+Y` for YOLO mode.
4. **Results**: Use `Tab` to navigate results, `Enter` on a file to open it, or edit the command on-the-fly.
