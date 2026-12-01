# Gera o executável TransforPDF.exe em .\bin
$ErrorActionPreference = 'Stop'
python -m pip install -r requirements.txt
# Saída em build\out para não conflitar com um TransforPDF.exe aberto em outra pasta
python -m PyInstaller --onefile --windowed --name TransforPDF --clean --noconfirm `
    --distpath build\out --workpath build\work --specpath build transforpdf.py
if ($LASTEXITCODE -ne 0) { throw "Falha no PyInstaller (código $LASTEXITCODE)" }
New-Item -ItemType Directory -Force bin | Out-Null
Copy-Item build\out\TransforPDF.exe bin\TransforPDF.exe -Force
Write-Host "Executável gerado em bin\TransforPDF.exe"
