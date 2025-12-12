"""
Local LLaMA Prompt Processor
Reads prompts from input/prompt.json and saves responses to output/
"""

import json
import os
import time
import threading
from datetime import datetime
from pathlib import Path
import requests
from tqdm import tqdm


# ============================================================================
# CONFIGURATION - Edit these values to customize the application
# ============================================================================

class Config:
    """Central configuration for all application settings"""

    # LLaMA Server Settings
    LLAMA_SERVER_URL = "http://localhost:11434"  # Ollama server URL
    SERVER_TIMEOUT = 5  # Connection test timeout (seconds)
    REQUEST_TIMEOUT = 300  # API request timeout (5 minutes)

    # Default Model Settings
    DEFAULT_MODEL = "llama3:8b"  # Default model to use
    DEFAULT_TEMPERATURE = 0.7  # Creativity (0.0-1.0)
    DEFAULT_MAX_TOKENS = 2000  # Maximum response length

    # Folder Paths
    INPUT_FOLDER = "input"  # Folder containing prompt files
    OUTPUT_FOLDER = "output"  # Folder for saving responses

    # Progress Bar Settings
    SHOW_PROGRESS = True  # Show progress indicator during generation
    PROGRESS_UPDATE_INTERVAL = 0.1  # Progress bar update interval (seconds)

    # Output Settings
    TIMESTAMP_FORMAT = "%Y%m%d_%H%M%S"  # Format for output filenames
    JSON_INDENT = 2  # JSON formatting indentation

# ============================================================================


class LocalLLaMAClient:
    """Client for interacting with local LLaMA model via API"""

    def __init__(self, base_url=None):
        """
        Initialize the LLaMA client

        Args:
            base_url: Base URL for the local LLaMA API (uses Config.LLAMA_SERVER_URL if None)
        """
        self.base_url = base_url or Config.LLAMA_SERVER_URL
        self.api_endpoint = f"{self.base_url}/api/generate"
        self.progress_bar = None
        self.stop_progress = False

    def test_connection(self):
        """Test connection to local LLaMA server"""
        try:
            response = requests.get(
                self.base_url, timeout=Config.SERVER_TIMEOUT)
            return response.status_code == 200
        except requests.exceptions.RequestException as e:
            print(f"Connection error: {e}")
            return False

    def _show_progress(self, desc="Processing"):
        """Show an indeterminate progress bar while waiting for response"""
        self.stop_progress = False
        with tqdm(desc=desc, bar_format='{desc}: {elapsed}', ncols=80) as pbar:
            while not self.stop_progress:
                time.sleep(Config.PROGRESS_UPDATE_INTERVAL)
                pbar.update()

    def generate_response(self, prompt, model=None, show_progress=None, **kwargs):
        """
        Generate response from local LLaMA model

        Args:
            prompt: The prompt text to send
            model: Model name (uses Config.DEFAULT_MODEL if None)
            show_progress: Show progress indicator (uses Config.SHOW_PROGRESS if None)
            **kwargs: Additional parameters (temperature, max_tokens, etc.)

        Returns:
            dict: Response containing generated text and metadata including duration
        """
        # Apply defaults from Config
        model = model or Config.DEFAULT_MODEL
        show_progress = show_progress if show_progress is not None else Config.SHOW_PROGRESS

        payload = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            **kwargs
        }

        try:
            # Start progress indicator in a separate thread
            if show_progress:
                progress_thread = threading.Thread(
                    target=self._show_progress,
                    args=(f"⏳ Generating response with {model}",)
                )
                progress_thread.daemon = True
                progress_thread.start()

            # Track start time
            start_time = time.time()

            response = requests.post(
                self.api_endpoint,
                json=payload,
                timeout=Config.REQUEST_TIMEOUT
            )

            # Calculate duration
            duration_seconds = time.time() - start_time

            # Stop progress indicator
            if show_progress:
                self.stop_progress = True
                progress_thread.join(timeout=1)

            response.raise_for_status()
            result = response.json()

            # Add duration in seconds to the response
            result['duration_seconds'] = round(duration_seconds, 2)

            return result

        except requests.exceptions.RequestException as e:
            # Stop progress indicator on error
            if show_progress:
                self.stop_progress = True

            return {
                "error": str(e),
                "success": False,
                "duration_seconds": 0
            }


class PromptProcessor:
    """Process prompts from input folder and save responses to output folder"""

    def __init__(self, input_folder=None, output_folder=None):
        """
        Initialize the processor

        Args:
            input_folder: Path to folder containing prompt.json (uses Config.INPUT_FOLDER if None)
            output_folder: Path to folder where responses will be saved (uses Config.OUTPUT_FOLDER if None)
        """
        self.input_folder = Path(input_folder or Config.INPUT_FOLDER)
        self.output_folder = Path(output_folder or Config.OUTPUT_FOLDER)
        self.client = LocalLLaMAClient()

        # Ensure folders exist
        self.input_folder.mkdir(exist_ok=True)
        self.output_folder.mkdir(exist_ok=True)

    def read_prompt(self, filename="prompt.json"):
        """
        Read prompt from JSON file

        Args:
            filename: Name of the prompt file

        Returns:
            dict: Prompt data
        """
        prompt_path = self.input_folder / filename

        if not prompt_path.exists():
            raise FileNotFoundError(f"Prompt file not found: {prompt_path}")

        with open(prompt_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def save_response(self, response_data, filename=None):
        """
        Save response to JSON file

        Args:
            response_data: Response data to save
            filename: Custom filename (optional, will auto-generate if None)

        Returns:
            Path: Path to saved response file
        """
        if filename is None:
            timestamp = datetime.now().strftime(Config.TIMESTAMP_FORMAT)
            filename = f"response_{timestamp}.json"

        response_path = self.output_folder / filename

        with open(response_path, 'w', encoding='utf-8') as f:
            json.dump(response_data, indent=Config.JSON_INDENT,
                      fp=f, ensure_ascii=False)

        return response_path

    def process_prompt(self, prompt_filename="prompt.json", model=None):
        """
        Process a single prompt file

        Args:
            prompt_filename: Name of the prompt file to process
            model: LLaMA model to use

        Returns:
            dict: Processing result with response and metadata
        """
        print(f"Reading prompt from: {self.input_folder / prompt_filename}")

        # Read prompt
        prompt_data = self.read_prompt(prompt_filename)

        # Extract prompt text and parameters
        if isinstance(prompt_data, str):
            prompt_text = prompt_data
            params = {}
            variables = {}
        elif isinstance(prompt_data, dict):
            # Check if using template format
            if "template" in prompt_data:
                template = prompt_data.get("template", "")
                variables = prompt_data.get("variables", {})

                # Replace template variables
                prompt_text = template
                for key, value in variables.items():
                    placeholder = "{" + key + "}"
                    prompt_text = prompt_text.replace(placeholder, str(value))

                print(f"\n📝 Template variables applied:")
                for key, value in variables.items():
                    print(f"   {key}: {value}")
            else:
                # Standard prompt format
                prompt_text = prompt_data.get("prompt", "")
                variables = {}

            # Exclude specific keys from params to avoid conflicts
            excluded_keys = ["prompt", "model", "template", "variables"]
            params = {k: v for k, v in prompt_data.items()
                      if k not in excluded_keys}
        else:
            raise ValueError("Invalid prompt format. Expected string or dict.")
            variables = {}

        # Set model from prompt data if provided, otherwise use Config default
        if isinstance(prompt_data, dict) and "model" in prompt_data:
            model = prompt_data.get("model")
        else:
            model = model or Config.DEFAULT_MODEL

        print(f"Submitting prompt to LLaMA model: {model}")
        print(f"Prompt: {prompt_text[:100]}..." if len(
            prompt_text) > 100 else f"Prompt: {prompt_text}")
        print()

        # Generate response with progress bar
        response = self.client.generate_response(
            prompt_text, model=model, **params)

        # Extract duration
        duration_seconds = response.get('duration_seconds', 0)

        # Prepare response data
        result = {
            "timestamp": datetime.now().isoformat(),
            "prompt": prompt_text,
            "model": model,
            "parameters": params,
            "variables": variables if variables else None,
            "response": response,
            "duration_seconds": duration_seconds,
            "success": "error" not in response
        }

        # Save response
        output_path = self.save_response(result)

        print(f"\n✓ Response generated in {duration_seconds}s")
        print(f"✓ Response saved to: {output_path}")

        return result

    def process_all_prompts(self, model=None):
        """
        Process all JSON files in the input folder

        Args:
            model: LLaMA model to use

        Returns:
            list: List of processing results
        """
        results = []

        for prompt_file in self.input_folder.glob("*.json"):
            try:
                print(f"\n{'='*60}")
                result = self.process_prompt(prompt_file.name, model=model)
                results.append(result)
            except Exception as e:
                print(f"Error processing {prompt_file.name}: {e}")
                results.append({
                    "filename": prompt_file.name,
                    "error": str(e),
                    "success": False
                })

        return results


def main():
    """Main entry point"""
    print("Local LLaMA Prompt Processor")
    print("=" * 60)

    # Initialize processor
    processor = PromptProcessor()

    # Test connection
    print("Testing connection to local LLaMA server...")
    if not processor.client.test_connection():
        print("⚠️  Warning: Could not connect to LLaMA server.")
        print("   Make sure your local LLaMA server is running (e.g., Ollama)")
        print(f"   Server URL: {Config.LLAMA_SERVER_URL}")
        return

    print("✓ Connected to LLaMA server")
    print()

    # Process prompts
    try:
        # Model will use Config.DEFAULT_MODEL unless overridden in prompt JSON
        # You can override here if needed: processor.process_all_prompts(model="llama3:8b")
        results = processor.process_all_prompts()

        # Summary
        print(f"\n{'='*60}")
        print(f"Processing complete!")
        print(f"Total prompts processed: {len(results)}")
        print(
            f"Successful: {sum(1 for r in results if r.get('success', False))}")
        print(
            f"Failed: {sum(1 for r in results if not r.get('success', False))}")

    except FileNotFoundError as e:
        print(f"Error: {e}")
        print("Please create a prompt.json file in the input/ folder")
    except Exception as e:
        print(f"Unexpected error: {e}")


if __name__ == "__main__":
    main()
