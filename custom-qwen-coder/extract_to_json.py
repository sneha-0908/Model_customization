import json
import shutil
import subprocess
import sys
from pathlib import Path

from docx import Document
from pypdf import PdfReader


MODEL_NAME = "my-coder"
SCHEMA_FILE = "schema.json"


def read_txt(path):
    return path.read_text(encoding="utf-8")


def read_pdf(path):
    reader = PdfReader(str(path))
    pages = []

    for page in reader.pages:
        page_text = page.extract_text() or ""
        if page_text.strip():
            pages.append(page_text)

    return "\n\n".join(pages)


def read_docx(path):
    document = Document(str(path))
    paragraphs = [paragraph.text for paragraph in document.paragraphs if paragraph.text.strip()]
    return "\n".join(paragraphs)


def read_document(path):
    suffix = path.suffix.lower()

    if suffix == ".txt":
        return read_txt(path)
    if suffix == ".pdf":
        return read_pdf(path)
    if suffix == ".docx":
        return read_docx(path)

    raise ValueError("Unsupported file type. Supported types are: .txt, .pdf, .docx")


def load_schema(script_dir):
    schema_path = script_dir / SCHEMA_FILE

    if not schema_path.exists():
        raise FileNotFoundError(f"Missing {SCHEMA_FILE}. Expected it at: {schema_path}")

    with schema_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def build_prompt(schema, document_text):
    schema_text = json.dumps(schema, indent=2)

    return f"""You are an expert business document extraction assistant.
Extract structured information from the business document below.
Return only valid JSON.

Rules:
Return only JSON.
Do not return markdown.
Do not explain anything.
Do not include comments.
Follow the exact JSON format provided.
If a value is missing, use an empty string, empty array, or null.
Do not hallucinate.
The final output must be parseable by Python json.loads().

JSON format:
{schema_text}

Business document:
{document_text}
"""


def build_retry_prompt(schema, invalid_output):
    schema_text = json.dumps(schema, indent=2)

    return f"""The previous response was not valid JSON.
Return only corrected valid JSON.
Do not return markdown.
Do not explain anything.
Do not include comments.
The final output must be parseable by Python json.loads().
Follow this exact JSON format:
{schema_text}

Invalid output:
{invalid_output}
"""


def run_ollama(full_prompt):
    if shutil.which("ollama") is None:
        raise FileNotFoundError("Ollama was not found. Install Ollama and make sure it is available in PATH.")

    result = subprocess.run(
        ["ollama", "run", MODEL_NAME],
        input=full_prompt,
        text=True,
        capture_output=True
    )

    if result.returncode != 0:
        error_text = result.stderr.strip() or "Ollama exited with an error."
        raise RuntimeError(error_text)

    return result.stdout.strip()


def parse_json_or_raise(output):
    if not output.strip():
        raise ValueError("The model returned an empty response.")

    return json.loads(output)


def extract_json(schema, document_text):
    first_prompt = build_prompt(schema, document_text)
    first_output = run_ollama(first_prompt)

    try:
        return parse_json_or_raise(first_output)
    except json.JSONDecodeError:
        retry_prompt = build_retry_prompt(schema, first_output)
        retry_output = run_ollama(retry_prompt)

        try:
            return parse_json_or_raise(retry_output)
        except json.JSONDecodeError as error:
            raise ValueError("Invalid JSON after retry.") from error


def main():
    if len(sys.argv) != 3:
        print("Usage: python extract_to_json.py input_document.pdf output.json")
        sys.exit(1)

    input_path = Path(sys.argv[1]).expanduser().resolve()
    output_path = Path(sys.argv[2]).expanduser().resolve()
    script_dir = Path(__file__).resolve().parent

    try:
        if not input_path.exists():
            raise FileNotFoundError(f"Input file does not exist: {input_path}")

        schema = load_schema(script_dir)
        document_text = read_document(input_path).strip()

        if not document_text:
            raise ValueError("The input document did not contain any extractable text.")

        extracted_data = extract_json(schema, document_text)

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with output_path.open("w", encoding="utf-8") as file:
            json.dump(extracted_data, file, indent=2, ensure_ascii=False)

        print(f"Input file: {input_path}")
        print(f"Output file: {output_path}")
        print("Success: JSON extraction complete.")

    except (FileNotFoundError, ValueError, RuntimeError, json.JSONDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
