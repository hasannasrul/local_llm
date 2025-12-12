# Configuration Guide

All configurable settings are now centralized at the top of `main.py` in the `Config` class. You can easily modify these values without searching through the entire code.

## Configuration Location

Open `main.py` and look for the `Config` class at the top (around lines 17-36):

```python
class Config:
    """Central configuration for all application settings"""

    # LLaMA Server Settings
    LLAMA_SERVER_URL = "http://localhost:11434"
    SERVER_TIMEOUT = 5
    REQUEST_TIMEOUT = 300

    # Default Model Settings
    DEFAULT_MODEL = "llama3:8b"
    DEFAULT_TEMPERATURE = 0.7
    DEFAULT_MAX_TOKENS = 2000

    # Folder Paths
    INPUT_FOLDER = "input"
    OUTPUT_FOLDER = "output"

    # Progress Bar Settings
    SHOW_PROGRESS = True
    PROGRESS_UPDATE_INTERVAL = 0.1

    # Output Settings
    TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"
    JSON_INDENT = 2
```

## Configuration Options

### LLaMA Server Settings

**`LLAMA_SERVER_URL`**

- Default: `"http://localhost:11434"`
- Change this if your Ollama server is running on a different host/port
- Example: `"http://192.168.1.100:11434"` for remote server

**`SERVER_TIMEOUT`**

- Default: `5` (seconds)
- Timeout for testing connection to the server
- Increase if your server is slow to respond

**`REQUEST_TIMEOUT`**

- Default: `300` (5 minutes)
- Maximum time to wait for response generation
- Increase for very long responses or slow models

### Default Model Settings

**`DEFAULT_MODEL`**

- Default: `"llama3:8b"`
- The model to use when not specified in prompt JSON
- Common options: `"llama2"`, `"llama3:8b"`, `"llama3:70b"`, `"mistral"`, `"codellama"`
- **This is the main setting you'll change most often**

**`DEFAULT_TEMPERATURE`**

- Default: `0.7`
- Controls randomness/creativity (0.0 = deterministic, 1.0 = very creative)
- Can be overridden in prompt JSON

**`DEFAULT_MAX_TOKENS`**

- Default: `2000`
- Maximum length of generated response
- Can be overridden in prompt JSON

### Folder Paths

**`INPUT_FOLDER`**

- Default: `"input"`
- Where prompt JSON files are stored
- Use absolute path if needed: `"/path/to/prompts"`

**`OUTPUT_FOLDER`**

- Default: `"output"`
- Where response JSON files are saved
- Use absolute path if needed: `"/path/to/responses"`

### Progress Bar Settings

**`SHOW_PROGRESS`**

- Default: `True`
- Show progress indicator during generation
- Set to `False` for cleaner output in logs

**`PROGRESS_UPDATE_INTERVAL`**

- Default: `0.1` (seconds)
- How often to update the progress bar
- Lower = smoother updates, higher = less CPU usage

### Output Settings

**`TIMESTAMP_FORMAT`**

- Default: `"%Y%m%d_%H%M%S"` → `20231212_143025`
- Format for output filenames
- Uses Python's `strftime` format codes

**`JSON_INDENT`**

- Default: `2`
- Spaces for JSON indentation
- Set to `None` for compact output (no formatting)

## Quick Changes

### Change the default model:

```python
DEFAULT_MODEL = "mistral"  # or "llama2", "codellama", etc.
```

### Use a remote Ollama server:

```python
LLAMA_SERVER_URL = "http://192.168.1.100:11434"
```

### Change input/output folders:

```python
INPUT_FOLDER = "prompts"
OUTPUT_FOLDER = "responses"
```

### Disable progress bar:

```python
SHOW_PROGRESS = False
```

### Increase timeout for slow models:

```python
REQUEST_TIMEOUT = 600  # 10 minutes
```

## Priority Order

Settings are applied in this order (highest to lowest priority):

1. **Values in prompt JSON** (per-prompt override)
2. **Config class values** (global defaults)
3. **Function parameters** (programmatic override)

Example: If you set `DEFAULT_MODEL = "llama2"` in Config, but your `prompt.json` has `"model": "llama3:8b"`, the prompt JSON value wins.

## No Code Changes Needed

After editing the Config class, just save `main.py` and run:

```bash
python main.py
```

All your changes will be applied automatically!
