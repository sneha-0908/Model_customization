# custom-qwen-coder

This project creates and uses a fully local Ollama model named `my-coder` for extracting structured JSON from business documents.

The local model is based on `qwen2.5-coder:7b` and is customized with permanent instructions in a `Modelfile`. This does not fine-tune the model or change model weights. It creates an Ollama model wrapper with custom behavior and parameters.

The Python extractor uses the local Ollama CLI only:

```powershell
ollama run my-coder
```

It does not use the Ollama HTTP API, `http://localhost:11434/api/generate`, or `requests`.

## Files

```text
custom-qwen-coder/
├── Modelfile
├── create-model.ps1
├── run-model.sh
├── run-model.ps1
├── extract_to_json.py
├── schema.json
├── requirements.txt
└── README.md
```

## Install Ollama

Install Ollama from:

```text
https://ollama.com/download
```

After installing, open a new terminal and check that Ollama is available:

```powershell
ollama --version
```

## Create The Local Model On Windows

From this folder, run:

```powershell
.\create-model.ps1
```

The script checks whether Ollama is installed, pulls `qwen2.5-coder:7b` if needed, and creates the local model:

```powershell
ollama create my-coder -f Modelfile
```

## Run The Model Manually

```powershell
ollama run my-coder
```

You can also run:

```powershell
.\run-model.ps1
```

On macOS or Linux:

```bash
./run-model.sh
```

## Install Python Dependencies

```powershell
pip install -r requirements.txt
```

Dependencies:

- `pypdf` for PDF text extraction
- `python-docx` for DOCX text extraction

This project does not install or use `requests`.

## Extract JSON From A Business Document

Required usage:

```powershell
python extract_to_json.py input_document.pdf output.json
```

Example:

```powershell
python extract_to_json.py .\contract.pdf .\contract.json
```

Supported document types:

- `txt`
- `pdf`
- `docx`

## Modify The Output JSON Format

Edit:

```text
schema.json
```

The extractor loads this file and asks the model to follow the same JSON format.

## Change The Model Name

The default local model name is:

```text
my-coder
```

To change it, replace `my-coder` in:

- `create-model.ps1`
- `run-model.ps1`
- `run-model.sh`
- `extract_to_json.py`
- `README.md`

## How It Works

1. `Modelfile` defines a local Ollama model based on `qwen2.5-coder:7b`.
2. `create-model.ps1` pulls the base model if needed and creates `my-coder`.
3. `extract_to_json.py` reads a `.txt`, `.pdf`, or `.docx` business document.
4. The script loads `schema.json` and builds an extraction prompt.
5. Python calls the local model through `subprocess.run(["ollama", "run", "my-coder"], ...)`.
6. The model output is validated with `json.loads()`.
7. If the first output is invalid JSON, the script retries once with a stricter correction prompt.
8. The final valid JSON is saved to the output path with indentation.
