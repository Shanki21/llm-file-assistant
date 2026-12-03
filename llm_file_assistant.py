import os
import json

from fs_tools import list_files, read_file, search_in_file, write_file
from dotenv import load_dotenv
from openai import OpenAI


load_dotenv()

if not os.getenv("OPENROUTER_API_KEY"):
    raise RuntimeError("OPENROUTER_API_KEY is missing. Add it to your .env file.")

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    )


TOOLS = [
    {
        "type": "function",
        "name": "read_file",
        "description": "Read a TXT, PDF, or DOCX resume and return its text and metadata.",
        "parameters": {
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": "Path to the resume file.",
                }
            },
            "required": ["filepath"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "list_files",
        "description": "List files in a directory, optionally filtered by extension.",
        "parameters": {
            "type": "object",
            "properties": {
                "directory": {
                    "type": "string",
                    "description": "Directory to list.",
                },
                "extension": {
                    "type": ["string", "null"],
                    "description": "File extension filter, such as .pdf, or null for all files.",
                },
            },
            "required": ["directory", "extension"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "write_file",
        "description": "Write text content to a file, creating parent directories if needed.",
        "parameters": {
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": "Path where the file should be saved.",
                },
                "content": {
                    "type": "string",
                    "description": "Text to write into the file.",
                },
            },
            "required": ["filepath", "content"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "search_in_file",
        "description": "Search a resume for a keyword without regard to case and return matches with context.",
        "parameters": {
            "type": "object",
            "properties": {
                "filepath": {
                    "type": "string",
                    "description": "Path to the resume file.",
                },
                "keyword": {
                    "type": "string",
                    "description": "Keyword to search for.",
                },
            },
            "required": ["filepath", "keyword"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]

TOOL_FUNCTIONS = {
    "read_file": read_file,
    "list_files": list_files,
    "search_in_file": search_in_file,
    "write_file": write_file,
}


def run_assistant(user_query: str) -> str:
    """Ask the model a question and run any filesystem tools it requests."""
    input_items = [
        {"role": "user", "content": user_query}
    ]

    for _ in range(8):
        response = client.responses.create(
            model="openrouter/free",
            instructions=(
                "You are an assistant that works with resume files. "
                "Use the provided tools to inspect or search files when needed. "
                "Use tool results as the source of truth. "
                "When asked to create a summary file, read the resume first, "
                "then write a concise summary to the requested output path."
            ),
            input=input_items,
            tools=TOOLS,
        )

        function_calls = [
            item for item in response.output
            if item.type == "function_call"
        ]

        if not function_calls:
            return response.output_text

        input_items.extend(response.output)

        for call in function_calls:
            arguments = json.loads(call.arguments)
            tool_result = TOOL_FUNCTIONS[call.name](**arguments)

            input_items.append({
                "type": "function_call_output",
                "call_id": call.call_id,
                "output": json.dumps(tool_result),
            })

    return "I stopped because the assistant exceeded the tool-call limit."

if __name__ == "__main__":
    query = input("What would you like me to do with your resume files? ")
    answer = run_assistant(query)
    print("\nAssistant:", answer)