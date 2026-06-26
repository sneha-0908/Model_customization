$ErrorActionPreference = "Stop"

function Test-OllamaInstalled {
    return $null -ne (Get-Command ollama -ErrorAction SilentlyContinue)
}

function Test-OllamaModelExists {
    param (
        [Parameter(Mandatory = $true)]
        [string]$ModelName
    )

    $models = ollama list
    return $models -match [regex]::Escape($ModelName)
}

if (-not (Test-OllamaInstalled)) {
    Write-Error "Ollama was not found. Install Ollama first, then run this script again: https://ollama.com/download"
}

$BaseModel = "qwen2.5-coder:7b"
$LocalModel = "my-coder-trial-pc"
$ModelFile = Join-Path $PSScriptRoot "Modelfile"

if (-not (Test-Path $ModelFile)) {
    Write-Error "Modelfile was not found at: $ModelFile"
}

Write-Host "Checking for base model: $BaseModel"
if (-not (Test-OllamaModelExists -ModelName $BaseModel)) {
    Write-Host "Base model not found. Pulling $BaseModel..."
    ollama pull $BaseModel
} else {
    Write-Host "Base model already exists."
}

Write-Host "Creating local model: $LocalModel"
ollama create $LocalModel -f $ModelFile

Write-Host ""
Write-Host "Success. Local Ollama model created: $LocalModel"
Write-Host ""
Write-Host "Run it manually with:"
Write-Host "  ollama run $LocalModel"
Write-Host ""
Write-Host "Extract JSON from a document with:"
Write-Host "  python extract_to_json.py input_document.pdf output.json"
