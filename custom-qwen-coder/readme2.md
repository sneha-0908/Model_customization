Run these commands from PowerShell, one by one.

```
cd C:\Users\sneha.gupta_simadvis\Documents\Model_customization\custom-qwen-coder
```

To create virtual environment:

```
python -m venv .venv
```

```
.\.venv\Scripts\Activate.ps1
```

```
pip install -r requirements.txt
```

To run model : (Change your local model name here)

```
.\create-model.ps1
```

Test the model manually:

```
ollama run my-coder
```

Exit manual chat with:

```
/bye
```



Where to change things:


1. Change permanent model instructions here:

```
C:\Users\sneha.gupta_simadvis\Documents\Model_customization\custom-qwen-coder\Modelfile
```

Edit the text inside:

```
SYSTEM """
...
"""
```

After changing `Modelfile`, run again:

```
.\create-model.ps1
```

2. Change JSON output fields here:

```
C:\Users\sneha.gupta_simadvis\Documents\Model_customization\custom-qwen-coder\schema.json
```

Example: add/remove fields like `invoice_number`, `vendor_name`, `due_date`, etc.

3. Change model name here if needed:

Current model name:

```
my-coder
```

Change it in these files:

```
create-model.ps1
run-model.ps1
run-model.sh
extract_to_json.py
```

For normal use, only change `Modelfile` and `schema.json`.
