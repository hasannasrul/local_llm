# Prompt Template Guide

## Template Format with Variables

You can now use templates with variables that get dynamically replaced. This is perfect for your blog generation use case!

### JSON Structure

```json
{
  "template": "Your prompt text with {variable1} and {variable2} placeholders",
  "variables": {
    "variable1": "value1",
    "variable2": "value2"
  },
  "model": "llama3:8b",
  "temperature": 0.7,
  "max_tokens": 3000
}
```

## Example 1: Blog Post Generation

```json
{
  "template": "You are an AI content generator...\n\n**Category**: {category}\n**Title**: {title}",
  "variables": {
    "category": "health",
    "title": "The Benefits of Daily Exercise for Mental Health"
  },
  "model": "llama3:8b",
  "temperature": 0.7,
  "max_tokens": 3000
}
```

## Example 2: Multiple Variables

```json
{
  "template": "Write a {tone} article about {topic} for {audience}. Include {sections} main sections.",
  "variables": {
    "tone": "professional",
    "topic": "artificial intelligence",
    "audience": "business executives",
    "sections": "5"
  },
  "model": "llama3:8b",
  "temperature": 0.8
}
```

## Standard Format (Still Supported)

If you don't need variables, you can still use the simple format:

```json
{
  "prompt": "Your direct prompt text here",
  "model": "llama3:8b",
  "temperature": 0.7
}
```

## How It Works

1. Put `{variable_name}` placeholders in your template
2. Define actual values in the `variables` object
3. The script automatically replaces all placeholders before sending to LLaMA
4. Variables are saved in the response JSON for reference

## Usage

1. Create your prompt file in `input/` folder:

   - `input/prompt.json`
   - `input/health_blog.json`
   - `input/motivation_post.json`
   - etc.

2. Run the script:

   ```bash
   python main.py
   ```

3. The script will:
   - Show which variables were applied
   - Display the first 100 chars of the final prompt
   - Generate the response with progress bar
   - Save everything to `output/` with timestamp

## Quick Change Variables

To generate blogs with different titles/categories, just update the `variables` section:

```json
{
  "template": "...(your full template)...",
  "variables": {
    "category": "poetry",
    "title": "The Art of Haiku: Ancient Wisdom in Modern Times"
  }
}
```

No need to duplicate the entire prompt template - just change the variables!
