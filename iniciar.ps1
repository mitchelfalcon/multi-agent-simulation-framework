param([int]$Port=8000)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
$python = '.\.venv-win\Scripts\python.exe'
if (!(Test-Path -LiteralPath $python)) {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        py -3 -m venv --without-pip .venv-win
    } else {
        python -m venv --without-pip .venv-win
    }
    if ($LASTEXITCODE -ne 0) { throw 'Instala Python 3.11 o superior.' }
}
& $python -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw 'Revisa las pruebas antes de iniciar.' }
& $python simulador.py --serve --port $Port
