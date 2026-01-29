import os
import yaml
from pathlib import Path
from dotenv import load_dotenv

APP_NAME = "ai-cli-chat"
CONFIG_DIR = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / APP_NAME
CONFIG_FILE = CONFIG_DIR / "config.yaml"
ENV_FILE = CONFIG_DIR / ".env"

DEFAULT_CONFIG = {
    "default_model": "gemini/gemini-3-flash-preview",
    "system_prompt": "You are a helpful AI assistant running in a CLI.",
    "code_theme": "monokai",
    "enable_search": False,
    "available_models": [
        "gemini/gemini-3-flash-preview",
        "anthropic/claude-opus-4-5-20251101",
        #"gpt-4o"
    ]
}

def load_config():
    """Load configuration from the config file, ensuring it exists."""
    if not CONFIG_DIR.exists():
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    
    if ENV_FILE.exists():
        load_dotenv(ENV_FILE)
    else:
        # Also try loading from local current directory .env for development
        load_dotenv()

    # Compatibility: litellm often expects GOOGLE_API_KEY for Gemini
    if "GEMINI_API_KEY" in os.environ and "GOOGLE_API_KEY" not in os.environ:
        os.environ["GOOGLE_API_KEY"] = os.environ["GEMINI_API_KEY"]


    config = DEFAULT_CONFIG.copy()
    
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r") as f:
                user_config = yaml.safe_load(f)
                if user_config:
                    config.update(user_config)
        except Exception as e:
            print(f"Warning: Could not parse config file: {e}")
    else:
        save_config(config)
        
    return config

def save_config(config):
    """Save the current configuration to file."""
    if not CONFIG_DIR.exists():
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
        
    with open(CONFIG_FILE, "w") as f:
        yaml.dump(config, f, default_flow_style=False)

def get_config_path():
    return CONFIG_FILE
