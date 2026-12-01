# TransforPDF

Converte todas as imagens de uma pasta em PDF com um clique.

- Cada imagem gera um PDF com o mesmo nome, na mesma pasta (`foto.jpg` → `foto.pdf`).
- Depois que o PDF é gerado e validado, a imagem original é enviada para a **Lixeira** (recuperável). Pode ser desativado na tela.
- Imagens que **já possuem** o PDF correspondente são **ignoradas** (nada é sobrescrito).
- Formatos: JPG, JPEG, JFIF, PNG, BMP, GIF, TIFF (multipágina), WEBP.
- Respeita a rotação EXIF das fotos e aplica fundo branco em imagens transparentes.
- Percorre também todas as subpastas, em qualquer nível (pode ser desativado na tela).

## Uso

1. Baixe [`bin/TransforPDF.exe`](bin/TransforPDF.exe) (ou na aba *Releases*).
2. Execute, clique em **Selecionar...** e escolha a pasta, confirme e a conversão começa.

Linha de comando (opcional):

```powershell
TransforPDF.exe "C:\minhas\fotos"                     # pasta e todas as subpastas; imagens vão para a Lixeira
TransforPDF.exe "C:\minhas\fotos" --sem-subpastas    # só a pasta selecionada
TransforPDF.exe "C:\minhas\fotos" --manter-imagens   # converte sem excluir as imagens
```

## Compilar a partir do código

Requer Python 3.10+.

```powershell
.\build.ps1
```
