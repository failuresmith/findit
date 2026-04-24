import typer
import asyncio
from rich.console import Console
from rich.prompt import Prompt
from .config import load_config, save_config
from .providers import OllamaProvider
from .engine import QueryEngine
from .tools import ToolManager
from .tui import QueryTUI
from .logger import LOG_FILE

app = typer.Typer()
console = Console()

@app.command()
def config():
    """Configure the LLM provider and model."""
    current_config = load_config()

    provider_url = Prompt.ask("Ollama Base URL", default=current_config.get("ollama_base_url", "http://localhost:11434"))
    provider = OllamaProvider(base_url=provider_url)

    models = asyncio.run(provider.list_models())
    if not models:
        console.print("[red]No models found in Ollama. Make sure Ollama is running.[/red]")
        return

    console.print("Available models:")
    for i, model in enumerate(models):
        console.print(f"{i}: {model}")

    model_idx = Prompt.ask("Select model index", default="0")
    try:
        selected_model = models[int(model_idx)]
    except (ValueError, IndexError):
        selected_model = models[0]

    current_config["ollama_base_url"] = provider_url
    current_config["model"] = selected_model
    save_config(current_config)
    console.print(f"[green]Configuration saved. Using model: {selected_model}[/green]")

@app.command()
def ask(
    prompt: str = typer.Argument(..., help="English prompt for the command"),
    yolo: bool = typer.Option(False, "--yolo", "-y", help="Run in YOLO mode (immediate execution)"),
    verbose: bool = typer.Option(False, "--verbose", "-v", help="Show internal reasoning and RAG context")
):
    """Convert an English prompt into a Linux CLI command and run it interactively."""
    cfg = load_config()
    if not cfg.get("model"):
        console.print("[yellow]No model configured. Running configuration...[/yellow]")
        config()
        cfg = load_config()
        if not cfg.get("model"):
            return

    provider = OllamaProvider(base_url=cfg["ollama_base_url"], model=cfg["model"])
    engine = QueryEngine(provider, verbose=verbose)
    tool_manager = ToolManager()

    # Warn about missing tools
    missing_tools = tool_manager.get_missing_tools()
    if missing_tools:
        console.print(f"[yellow]Warning: The following tools are missing: {', '.join(missing_tools)}[/yellow]")
        console.print("[yellow]The tool will try to fall back to alternatives if possible.[/yellow]\n")

    if verbose:
        console.print(f"[dim]Logging internals to: {LOG_FILE}[/dim]")

    with console.status("[bold green]Analyzing prompt..."):
        try:
            intent = asyncio.run(engine.extract_intent(prompt))
            if verbose:
                console.print("\n[bold blue]EXTRACTED INTENT:[/bold blue]")
                console.print(intent.model_dump())

            result = asyncio.run(engine.generate_command(prompt, intent))
            if verbose:
                console.print("\n[bold blue]GENERATED COMMAND DETAILS:[/bold blue]")
                console.print(result.model_dump())
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")
            return

    console.print(f"\n[bold]Generated Command:[/bold] [green]{result.command}[/green]")
    console.print(f"[bold]Explanation:[/bold] {result.explanation}\n")

    if yolo or typer.confirm("Open in interactive TUI?"):
        tui = QueryTUI(result.command, engine, tool_manager, yolo_mode=yolo)
        tui.run()

if __name__ == "__main__":
    app()
