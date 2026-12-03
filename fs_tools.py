import json
from pathlib import Path
from zipfile import BadZipFile
from datetime import datetime
from docx import Document
from pypdf import PdfReader
from pypdf.errors import PyPdfError


def read_file(filepath: str) -> dict:
    """Read a TXT, PDF, or DOCX resume and return its text and metadata."""
    path = Path(filepath)
    extension = path.suffix.lower()

    if extension not in {".txt", ".pdf", ".docx"}:
        return {"success": False, "error": "Supported formats: TXT, PDF, and DOCX."}

    try:
        if extension == ".txt":
            content = path.read_text(encoding="utf-8-sig")

        elif extension == ".pdf":
            with path.open("rb") as pdf_file:
                reader = PdfReader(pdf_file)
                if reader.is_encrypted:
                    return {"success": False, "error": "This PDF is encrypted."}

                pages = [page.extract_text() or "" for page in reader.pages]

            content = "\n".join(pages).strip()
            if not content:
                return {
                    "success": False,
                    "error": "No text could be extracted. The PDF may be a scan.",
                }

        else:
            with path.open("rb") as docx_file:
                document = Document(docx_file)

            paragraphs = [paragraph.text for paragraph in document.paragraphs]
            content = "\n".join(paragraphs).strip()
            if not content:
                return {
                    "success": False,
                    "error": "No paragraph text found in the DOCX.",
                }

        return {
            "success": True,
            "content": content,
            "metadata": {
                "name": path.name,
                "extension": extension,
                "size_bytes": path.stat().st_size,
            },
        }

    except FileNotFoundError:
        return {"success": False, "error": f"File not found: {path}"}
    except UnicodeDecodeError:
        return {"success": False, "error": "The text file must use UTF-8 encoding."}
    except BadZipFile:
        return {"success": False, "error": "The DOCX file is damaged or invalid."}
    except PyPdfError:
        return {"success": False, "error": "The PDF could not be read. It may be damaged."}
    except OSError as error:
        return {"success": False, "error": str(error)}

def list_files(directory: str, extension: str = None) -> list:
    """List files in a directory, optionally filtered by extension."""
    folder = Path(directory)

    if not folder.is_dir():
        return []

    files = []

    for path in folder.iterdir():
        if not path.is_file():
            continue

        if extension and path.suffix.lower() != extension.lower():
            continue

        modified = datetime.fromtimestamp(path.stat().st_mtime).astimezone()

        files.append({
            "name": path.name,
            "path": str(path),
            "size_bytes": path.stat().st_size,
            "modified": modified.isoformat(timespec="seconds"),
        })

    return files

def search_in_file(filepath: str, keyword: str) -> dict:
    """Search a resume without regard to case and return matches with context."""
    if not keyword.strip():
        return {"success": False, "error": "Keyword cannot be empty."}

    result = read_file(filepath)
    if not result["success"]:
        return result

    content = result["content"]
    search_text = content.lower()
    search_keyword = keyword.lower()
    matches = []
    start = 0
    context_size = 40

    while True:
        position = search_text.find(search_keyword, start)
        if position == -1:
            break

        context_start = max(0, position - context_size)
        context_end = min(len(content), position + len(keyword) + context_size)

        matches.append({
            "match": content[position:position + len(keyword)],
            "position": position,
            "context": content[context_start:context_end],
        })

        start = position + len(keyword)

    return {
        "success": True,
        "filepath": filepath,
        "keyword": keyword,
        "match_count": len(matches),
        "matches": matches,
    }

def write_file(filepath: str, content: str) -> dict:
    """Write text to a file, creating parent directories as needed."""
    path = Path(filepath)

    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

        return {
            "success": True,
            "filepath": str(path),
            "size_bytes": path.stat().st_size,
        }
    except OSError as error:
        return {
            "success": False,
            "filepath": str(path),
            "error": str(error),
        }

if __name__ == "__main__":
    result = read_file("resumes/resume_aarav.txt")
    print(json.dumps(result, indent=2))