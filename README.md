# TransforPDF

Converte todas as imagens de uma pasta em PDF com um clique.

- Cada imagem gera um PDF com o mesmo nome, na mesma pasta (`foto.jpg` → `foto.pdf`).
- Imagens que **já possuem** o PDF correspondente são **ignoradas** (nada é sobrescrito).
- Formatos: JPG, JPEG, JFIF, PNG, BMP, GIF, TIFF (multipágina), WEBP.
- Respeita a rotação EXIF das fotos e aplica fundo branco em imagens transparentes.
- Opção para incluir subpastas.

## Uso

1. Baixe [`bin/TransforPDF.exe`](bin/TransforPDF.exe) (ou na aba *Releases*).
2. Execute, clique em **Selecionar...** e escolha a pasta — a conversão começa automaticamente.

Linha de comando (opcional):

```powershell
TransforPDF.exe "C:\minhas\fotos" --recursivo
```

## Compilar a partir do código

Requer Python 3.10+.

```powershell
.\build.ps1
```
