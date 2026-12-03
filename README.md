# LLM-Powered File System Assistant

A Python assistant that uses an LLM to read, list, search, and write resume files. It supports TXT, PDF, and DOCX input files.

## Features

- Read resume text and return file metadata.
- List files in a directory, with an optional extension filter.
- Search resumes for a keyword without regard to case and return matching context.
- Write text to a file and create missing output directories.
- Use LLM function calling to select and run filesystem tools from natural-language requests.

## Project structure

```text
llm-file-assistant/
├── fs_tools.py
├── llm_file_assistant.py
├── requirements.txt
├── resumes/
│   ├── resume_aarav.pdf
│   ├── resume_aarav.txt
│   ├── resume_kabir.txt
│   ├── resume_meera.docx
│   ├── resume_priya.txt
│   └── resume_rohan.txt
├── output/
└── .env.example
```

## Requirements

- Python 3.12 or later
- An OpenRouter API key, or an OpenAI API key with available API credit

## Setup on Windows

Open PowerShell in the project folder and create a virtual environment:

```powershell
python -m venv .venv
```

Install the dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Create a `.env` file in the project folder:

```text
OPENROUTER_API_KEY=your_key_here
```

Keep `.env` private. Do not commit it to GitHub.

Run the assistant:

```powershell
.\.venv\Scripts\python.exe llm_file_assistant.py
```

## Example requests

```text
Read all resumes in the resumes folder and tell me each candidate's name.
```

```text
Find all resumes that mention Python and list each matching candidate with their resume filename.
```

```text
Read resumes/resume_aarav.pdf and create a concise summary in output/aarav_summary.txt.
```

## Use filesystem tools directly

List every resume:

```powershell
.\.venv\Scripts\python.exe -c "from fs_tools import list_files; print(list_files('resumes'))"
```

List only PDFs:

```powershell
.\.venv\Scripts\python.exe -c "from fs_tools import list_files; print(list_files('resumes', '.pdf'))"
```

Search a resume:

```powershell
.\.venv\Scripts\python.exe -c "from fs_tools import search_in_file; print(search_in_file('resumes/resume_aarav.txt', 'python'))"
```

## Security

- Store API keys in `.env` and keep `.env` out of version control.
- Use dummy resumes for demonstrations and avoid committing personal resume data.
- Review output paths when asking the assistant to create files.

## Limitations

- PDF text extraction can have missing spaces or formatting differences.
- Scanned PDFs may not contain extractable text.
- DOCX extraction currently reads paragraph text. Text inside Word tables may not be included.
- Free model availability and request limits depend on the provider.

## Demo video

Record a 2–3 minute walkthrough showing:

1. The project files and sample resumes.
2. A request to list and identify the resumes.
3. A keyword search for Python.
4. A request to create a summary file.
5. The generated summary opened from the output folder.