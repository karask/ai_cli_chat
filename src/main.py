import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.live import Live
from rich.panel import Panel
# from rich.prompt import Prompt
from prompt_toolkit import PromptSession
from prompt_toolkit.styles import Style as PromptStyle
from prompt_toolkit.key_binding import KeyBindings

try:
    # When running as a package (python -m src.main)
    from .config import load_config, save_config, get_config_path
    from .client import ChatClient
except ImportError:
    # When running as standalone (PyInstaller or direct execution)
    from config import load_config, save_config, get_config_path
    from client import ChatClient

app = typer.Typer()
console = Console()

@app.command()
def chat():
    """Start the chat session."""
    config = load_config()
    model = config["default_model"]
    system_prompt = config["system_prompt"]
    code_theme = config.get("code_theme", "monokai")
    enable_search = config.get("enable_search", False)
    
    # Load available models for cycling
    available_models = config.get("available_models", [model])
    if model not in available_models:
        available_models.insert(0, model)

    client = ChatClient(model=model, system_prompt=system_prompt, enable_search=enable_search)
    
    console.print(f"[bold green]Starting chat with {model}...[/bold green]")
    if enable_search:
        console.print("[bold cyan]Web Search: ENABLED[/bold cyan]")
    
    # console.print(f"Config file: {get_config_path()}")
    
    # Debug/Validation for API Key
    import os
    if "gemini" in model.lower():
        key = os.environ.get("GEMINI_API_KEY")
        if not key:
             console.print("[bold red]ERROR: GEMINI_API_KEY not found in environment![/bold red]")
             console.print(f"Please make sure it is set in {get_config_path().parent / '.env'}")
        else:
             pass

    console.print("[dim]Type 'exit' or 'quit' to end the session.[/dim]")
    console.print("[dim]Shortcuts: [bold]Ctrl+O[/bold] to switch models, [bold]Ctrl+A/E[/bold] for navigation.[/dim]\n")

    # Setup Key Bindings
    bindings = KeyBindings()
    
    @bindings.add('c-o')
    def _(event):
        """Switch to the next model."""
        current_idx = -1
        try:
            current_idx = available_models.index(client.model)
        except ValueError:
            pass
        
        next_idx = (current_idx + 1) % len(available_models)
        new_model = available_models[next_idx]
        client.model = new_model
        
        # Force prompt refresh (empty app refresh often works)
        # However, updating the model variable is enough for the dynamic prompt function below.
        pass

    # Setup Prompt Toolkit Session
    style = PromptStyle.from_dict({
        'prompt': 'bold #0000ff',  # Blue prompt
        'model-label': 'bold #00aa00',
    })
    session = PromptSession(style=style, key_bindings=bindings)

    while True:
        try:
            # Dynamic prompt to show current model
            def get_prompt():
                return [
                    ('class:model-label', f"({client.model}) "),
                    ('class:prompt', 'You: ')
                ]

            user_input = session.prompt(get_prompt)
            
            if user_input.lower() in ["exit", "quit"]:
                console.print("[yellow]Goodbye![/yellow]")
                break
                
            if not user_input.strip():
                continue

            # AI Response Streaming
            print() # Spacer
            console.print("[bold purple]AI[/bold purple]")
            
            response_text = ""
            with Live(Markdown(""), console=console, refresh_per_second=10) as live:
                for chunk in client.chat_stream(user_input):
                    response_text += chunk
                    live.update(Markdown(response_text, code_theme=code_theme))
            
            print() # Spacer

        except KeyboardInterrupt:
            # Handle Ctrl+C gracefully
            continue
        except EOFError:
            # Handle Ctrl+D to exit
            console.print("\n[yellow]Goodbye![/yellow]")
            break
        except Exception as e:
            console.print(f"\n[red]Error: {e}[/red]")

@app.command()
def config(
    model: str = typer.Option(None, help="Set the default model"),
    theme: str = typer.Option(None, help="Set the syntax highlighting theme"),
    search: bool = typer.Option(None, help="Enable or disable web search (true/false)")
):
    """Update configuration settings."""
    cfg = load_config()
    updated = False
    
    if model:
        cfg["default_model"] = model
        updated = True
        console.print(f"Default model set to: [bold]{model}[/bold]")
        
    if theme:
        cfg["code_theme"] = theme
        updated = True
        console.print(f"Code theme set to: [bold]{theme}[/bold]")

    if search is not None:
        cfg["enable_search"] = search
        updated = True
        status = "ENABLED" if search else "DISABLED"
        console.print(f"Web Search set to: [bold]{status}[/bold]")
        
    if updated:
        save_config(cfg)
        console.print("[green]Configuration updated successfully.[/green]")
    else:
        console.print(cfg)

if __name__ == "__main__":
    app()
