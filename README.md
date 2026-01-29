# AI CLI Chat Walkthrough

Application installed in: `/home/kostas/.gemini/antigravity/scratch/ai_cli_chat`

## Setup API Keys
Before chatting, you need to provide your API keys.
The configuration directory has been created at: `~/.config/ai-cli-chat/`

1. Create/Edit the `.env` file:
   ```bash
   nano ~/.config/ai-cli-chat/.env
   ```
2. Add your keys:
   ```env
   # Example
   GEMINI_API_KEY=your_key_here
   ANTHROPIC_API_KEY=your_key_here
   OPENAI_API_KEY=your_key_here
   ```

## Usage

### Start Chatting
```bash
cd /home/kostas/.gemini/antigravity/scratch/ai_cli_chat
source venv/bin/activate
python -m src.main chat
```

### Configure
Change the default model:
```bash
python -m src.main config --model "claude-3-opus-20240229"
```

Change the syntax highlighting theme:
```bash
python -m src.main config --theme "dracula"
```
Available themes depend on `pygments` (e.g., monokai, friendly, github-dark, dracula).

## Features
- **Streaming**: Responses appear in real-time.
- **Markdown**: Code blocks and tables are rendered beautifully.
- **History**: Use your terminal scrollbar to view past conversation.
