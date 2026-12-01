# Gera o executável TransforPDF.exe em .\bin
python -m pip install -r requirements.txt
python -m PyInstaller --onefile --windowed --name TransforPDF --clean --noconfirm transforpdf.py
New-Item -ItemType Directory -Force bin | Out-Null
Copy-Item dist\TransforPDF.exe bin\TransforPDF.exe -Force
