# Local LLaMA Prompt Processor

A Python boilerplate for connecting to a local LLaMA model, reading prompts from JSON files, and saving responses as JSON.

## Features

- 🔌 Connect to local LLaMA models (via Ollama or similar)
- 📥 Read prompts from JSON files in the `input/` folder
- 💾 Save responses as JSON in the `output/` folder
- ⚙️ Configurable model parameters (temperature, max_tokens, etc.)
- 📦 Process single or multiple prompt files
- ⏱️ Automatic timestamping of responses

## Project Structure

```
local_llm/
├── main.py              # Main application script
├── requirements.txt     # Python dependencies
├── input/              # Folder for prompt JSON files
│   └── prompt.json     # Example prompt file
└── output/             # Folder where responses are saved
    └── response_*.json # Generated response files
```

## Prerequisites

You need a local LLaMA server running. The most popular option is **Ollama**.

### Installing Ollama (recommended)

1. Visit [https://ollama.ai](https://ollama.ai) and download Ollama for macOS
2. Install and run Ollama
3. Pull a model (e.g., `ollama pull llama2`)

The server will be available at `http://localhost:11434`

## Installation

1. **Clone or navigate to the project directory:**

   ```bash
   cd /Users/hasan/Nasrul/Learning/Python/ML/local_llm
   ```

2. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## Usage

### 1. Create a Prompt File

Create or edit `input/prompt.json`:

**Simple format (just text):**

```json
"What is machine learning? Explain in simple terms."
```

**Advanced format (with parameters):**

```json
{
  "prompt": "What is the capital of France? Provide a brief explanation.",
  "model": "llama2",
  "temperature": 0.7,
  "max_tokens": 500
}
```

### 2. Run the Processor

```bash
python main.py
```

### 3. Check the Output

The response will be saved in the `output/` folder with a timestamp:

- `output/response_20231212_143025.json`

## Prompt JSON Format

### Simple Format

Just provide the prompt text as a string:

```json
"Your prompt here"
```

### Full Format

```json
{
  "prompt": "Your prompt text here",
  "model": "llama3:8b",
  "temperature": 0.7,
  "max_tokens": 1000,
  "top_p": 0.9,
  "top_k": 40
}
```

**Parameters:**

- `prompt` (required): The text prompt to send to the model
- `model` (optional): Model name (default: "llama2")
- `temperature` (optional): Controls randomness (0.0-1.0)
- `max_tokens` (optional): Maximum response length
- `top_p` (optional): Nucleus sampling parameter
- `top_k` (optional): Top-k sampling parameter

## Response JSON Format

The output JSON contains:

```json
{
  "timestamp": "2023-12-12T14:30:25.123456",
  "prompt": "Your original prompt",
  "model": "llama2",
  "parameters": {
    "temperature": 0.7,
    "max_tokens": 500
  },
  "response": {
    "model": "llama3:8b",
    "response": "Generated text response...",
    "context": [...],
    "total_duration": 5000000000
  },
  "success": true
}
```

## Processing Multiple Prompts

The script automatically processes **all JSON files** in the `input/` folder. Simply add multiple JSON files:

```
input/
├── prompt1.json
├── prompt2.json
└── prompt3.json
```

Run `python main.py` and all prompts will be processed sequentially.

## Customization

### Change the Model

Edit `main.py` and modify the `model_name` variable:

```python
model_name = "llama3"  # or "mistral", "codellama", etc.
```

### Change the Server URL

If your LLaMA server is on a different address:

```python
processor = PromptProcessor()
processor.client.base_url = "http://192.168.1.100:11434"
```

### Use as a Library

You can import and use the classes in your own code:

```python
from main import LocalLLaMAClient, PromptProcessor

# Direct client usage
client = LocalLLaMAClient()
response = client.generate_response("Hello, world!", model="llama3:8b")

# Processor usage
processor = PromptProcessor()
result = processor.process_prompt("my_prompt.json")
```

## Troubleshooting

### "Could not connect to LLaMA server"

- Make sure Ollama (or your LLaMA server) is running
- Check if the server is accessible at `http://localhost:11434`
- Verify the model is installed: `ollama list`

### "Prompt file not found"

- Ensure `prompt.json` exists in the `input/` folder
- Check the file has valid JSON syntax

### Timeout errors

- Increase the timeout in `main.py` (default: 300 seconds)
- Use a smaller model or reduce `max_tokens`

## Available Models

With Ollama, you can use:

- `llama2` - Meta's Llama 2
- `llama3` - Meta's Llama 3
- `mistral` - Mistral AI's model
- `codellama` - Code-specialized Llama
- And many more...

Pull models with: `ollama pull <model-name>`

## License

This is a boilerplate template - feel free to use and modify as needed.
