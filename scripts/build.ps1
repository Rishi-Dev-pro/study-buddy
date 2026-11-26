param([string] $Python)

$ErrorActionPreference = 'Stop'
$ProjectRoot = Split-Path -Parent $PSScriptRoot
Push-Location -LiteralPath $ProjectRoot
try {
    if (-not $Python) {
        $Python = Join-Path $ProjectRoot '.venv\Scripts\python.exe'
    }
    if (-not (Test-Path -LiteralPath $Python -PathType Leaf)) {
        throw 'Create the virtual environment and install requirements-dev.txt first, or pass the Python executable with -Python.'
    }
    & $Python -m PyInstaller --clean --noconfirm DayFlow.spec
    if ($LASTEXITCODE -ne 0) {
        throw "PyInstaller exited with code $LASTEXITCODE."
    }
    Write-Output (Join-Path $ProjectRoot 'dist\DayFlow\DayFlow.exe')
}
finally {
    Pop-Location
}
