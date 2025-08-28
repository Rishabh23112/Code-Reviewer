# Empathetic Code Reviewer

Transform critical code review comments into supportive, actionable guidance and produce a polished Markdown report.

## Overview
This tool reads a code snippet and a list of review comments from a JSON file, then generates an empathetic review report. It runs fully offline by default and can optionally use online APIs when keys are provided.

## Features
- Rephrases harsh comments into constructive feedback
- Explains the “why” behind suggestions
- Heuristically proposes small, safe code improvements
- Adds authoritative documentation links (online via Perplexity API, with offline fallbacks)
- Saves a tidy Markdown report: `empathetic_review_output.md`

## Project Structure
- `main.py`: CLI entry point and core reviewer logic
- `sample_input.json`: Example input schema
- `test_examples.py`: Runs two example scenarios and saves outputs
- `requirement.txt`: Python dependencies

## Requirements
- Python 3.9+
- Recommended: virtual environment

Install dependencies:
```bash
pip install -r requirement.txt
```

## Configuration (optional)
Set environment variables (e.g., in a `.env` file) if you want online generation and authoritative links:
- `GEMINI_API_KEY`: Enables online generation with Gemini; falls back to offline mode if absent
- `PERPLEXITY_API_KEY`: Fetches 3–4 authoritative links per comment; falls back to offline heuristics if absent

Example `.env`:
```env
GEMINI_API_KEY=your_gemini_key_here
PERPLEXITY_API_KEY=your_perplexity_key_here
```

## Usage
Run with your own JSON file from the project directory:
```bash
python main.py sample_input.json
```
You should see a confirmation line like:
```
File Loaded input from: sample_input.json
```
If no file is provided, the tool uses a built-in example.

### Expected JSON Schema
```json
{
  "code_snippet": "def foo():\n    return 42",
  "review_comments": [
    "Consider adding a docstring.",
    "Magic number 42 could use a named constant."
  ]
}
```
- `code_snippet` (string): The code you want reviewed
- `review_comments` (array of strings): Raw feedback to transform

### Output
- The report is written to `empathetic_review_output.md` in the project root.
- It includes:
  - A code section
  - Rephrased, supportive feedback per comment
  - Rationale (the “why”)
  - Suggested improvements and links
  - An overall encouraging summary
  - A “Proposed Improved Code” section when applicable

## Examples / Tests
Run the bundled examples:
```bash
python test_examples.py
```
This produces `test_output_1.md` and `test_output_2.md` with sample reports.

## Troubleshooting
- Not seeing your changes reflected?
  - Ensure you run: `python main.py path\to\your.json`
  - Confirm the console shows: `File Loaded input from: ...`
  - Check the timestamp at the top of `empathetic_review_output.md`
  - Validate your JSON syntax
- Missing API keys? The tool still works offline with built-in logic and fallback links.


## License
This project is provided as-is for educational and evaluation purposes.
