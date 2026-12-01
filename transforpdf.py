"""TransforPDF - converte todas as imagens de uma pasta em PDF com um clique.

Cada imagem gera um PDF com o mesmo nome (foto.jpg -> foto.pdf) e, depois que o
PDF é gerado e validado, a imagem original vai para a Lixeira do Windows.
Imagens que já possuem o PDF correspondente são ignoradas (não são tocadas).
"""

from __future__ import annotations

import os
import queue
import sys
import threading
from dataclasses import dataclass
from pathlib import Path
from tkinter import BooleanVar, StringVar, Tk, filedialog, messagebox, ttk
from tkinter.scrolledtext import ScrolledText

from PIL import Image, ImageOps, ImageSequence
from send2trash import send2trash

APP_NAME = "TransforPDF"
EXTENSOES = {".jpg", ".jpeg", ".png", ".bmp", ".gif", ".tif", ".tiff", ".webp", ".jfif"}


@dataclass
class Resultado:
    convertidos: int = 0
    ignorados: int = 0
    excluidos: int = 0
    erros: int = 0


def listar_imagens(pasta: Path, recursivo: bool) -> list[Path]:
    padrao = pasta.rglob("*") if recursivo else pasta.glob("*")
    return sorted(p for p in padrao if p.is_file() and p.suffix.lower() in EXTENSOES)


def _para_rgb(img: Image.Image) -> Image.Image:
    img = ImageOps.exif_transpose(img)
    if img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info):
        img = img.convert("RGBA")
        fundo = Image.new("RGB", img.size, (255, 255, 255))
        fundo.paste(img, mask=img.split()[-1])
        return fundo
    return img.convert("RGB")


def converter_imagem(origem: Path, destino: Path) -> None:
    with Image.open(origem) as img:
        paginas = [_para_rgb(frame.copy()) for frame in ImageSequence.Iterator(img)]
        # GIF animado vira apenas o primeiro quadro; TIFF multipágina vira várias páginas.
        if origem.suffix.lower() == ".gif":
            paginas = paginas[:1]
    temporario = destino.with_suffix(".pdf.tmp")
    try:
        paginas[0].save(temporario, "PDF", resolution=100.0, save_all=True, append_images=paginas[1:])
        os.replace(temporario, destino)
    finally:
        if temporario.exists():
            temporario.unlink()


def pdf_valido(caminho: Path) -> bool:
    if not caminho.is_file() or caminho.stat().st_size < 100:
        return False
    with open(caminho, "rb") as f:
        return f.read(5) == b"%PDF-"


def converter_pasta(pasta: Path, recursivo: bool, log, excluir: bool = True) -> Resultado:
    resultado = Resultado()
    imagens = listar_imagens(pasta, recursivo)
    if not imagens:
        log("Nenhuma imagem encontrada.")
        return resultado
    log(f"{len(imagens)} imagem(ns) encontrada(s).")
    for imagem in imagens:
        destino = imagem.with_suffix(".pdf")
        nome = imagem.relative_to(pasta)
        if destino.exists():
            resultado.ignorados += 1
            log(f"[ignorado] {nome} (PDF já existe)")
            continue
        try:
            converter_imagem(imagem, destino)
        except Exception as exc:  # noqa: BLE001 - registra e segue para a próxima
            resultado.erros += 1
            log(f"[erro] {nome}: {exc}")
            continue
        if not pdf_valido(destino):
            resultado.erros += 1
            log(f"[erro] {nome}: PDF gerado inválido, imagem mantida")
            continue
        resultado.convertidos += 1
        if not excluir:
            log(f"[ok] {nome} -> {destino.name}")
            continue
        try:
            send2trash(str(imagem))
            resultado.excluidos += 1
            log(f"[ok] {nome} -> {destino.name} (imagem enviada para a Lixeira)")
        except Exception as exc:  # noqa: BLE001
            log(f"[aviso] {nome} -> {destino.name}, mas não foi possível excluir a imagem: {exc}")
    return resultado


class App:
    def __init__(self, root: Tk) -> None:
        self.root = root
        self.fila: queue.Queue[str | Resultado] = queue.Queue()
        self.pasta = StringVar()
        self.recursivo = BooleanVar(value=True)
        self.excluir = BooleanVar(value=True)

        root.title(APP_NAME)
        root.geometry("680x460")
        root.minsize(520, 360)

        frame = ttk.Frame(root, padding=12)
        frame.pack(fill="both", expand=True)

        linha = ttk.Frame(frame)
        linha.pack(fill="x")
        ttk.Label(linha, text="Pasta:").pack(side="left")
        ttk.Entry(linha, textvariable=self.pasta).pack(side="left", fill="x", expand=True, padx=6)
        ttk.Button(linha, text="Selecionar...", command=self.selecionar).pack(side="left")

        ttk.Checkbutton(frame, text="Incluir subpastas (todos os níveis)", variable=self.recursivo).pack(anchor="w", pady=(8, 0))
        ttk.Checkbutton(
            frame, text="Excluir as imagens após converter (vão para a Lixeira)", variable=self.excluir
        ).pack(anchor="w")

        self.botao = ttk.Button(frame, text="Converter tudo para PDF", command=self.iniciar)
        self.botao.pack(fill="x", pady=10, ipady=6)

        self.progresso = ttk.Progressbar(frame, mode="indeterminate")
        self.progresso.pack(fill="x")

        self.log_box = ScrolledText(frame, height=14, state="disabled", font=("Consolas", 9))
        self.log_box.pack(fill="both", expand=True, pady=(10, 0))

        self.status = ttk.Label(frame, text="Selecione uma pasta e clique em converter.")
        self.status.pack(anchor="w", pady=(6, 0))

    def selecionar(self) -> None:
        escolhida = filedialog.askdirectory(title="Selecione a pasta com as imagens")
        if escolhida:
            self.pasta.set(escolhida)
            self.iniciar()  # um clique: selecionou, converteu

    def log(self, msg: str) -> None:
        self.fila.put(msg)

    def iniciar(self) -> None:
        pasta = Path(self.pasta.get().strip())
        if not self.pasta.get().strip() or not pasta.is_dir():
            messagebox.showwarning(APP_NAME, "Selecione uma pasta válida.")
            return
        excluir = self.excluir.get()
        if excluir and not messagebox.askyesno(
            APP_NAME,
            f"Converter as imagens de:\n{pasta}\n\n"
            "As imagens convertidas serão enviadas para a Lixeira. Continuar?",
        ):
            return
        self.botao.config(state="disabled")
        self.progresso.start(12)
        self.log_box.config(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.config(state="disabled")
        self.status.config(text="Convertendo...")
        recursivo = self.recursivo.get()
        threading.Thread(
            target=lambda: self.fila.put(converter_pasta(pasta, recursivo, self.log, excluir)), daemon=True
        ).start()
        self.root.after(100, self.processar_fila)

    def processar_fila(self) -> None:
        while not self.fila.empty():
            item = self.fila.get()
            if isinstance(item, Resultado):
                self.finalizar(item)
                return
            self.log_box.config(state="normal")
            self.log_box.insert("end", item + "\n")
            self.log_box.see("end")
            self.log_box.config(state="disabled")
        self.root.after(100, self.processar_fila)

    def finalizar(self, r: Resultado) -> None:
        self.progresso.stop()
        self.botao.config(state="normal")
        texto = (
            f"Concluído: {r.convertidos} convertido(s), {r.excluidos} imagem(ns) na Lixeira, "
            f"{r.ignorados} ignorado(s), {r.erros} erro(s)."
        )
        self.status.config(text=texto)
        messagebox.showinfo(APP_NAME, texto)


def main() -> None:
    # Modo linha de comando: transforpdf.exe <pasta> [--sem-subpastas] [--manter-imagens]
    if len(sys.argv) > 1:
        pasta = Path(sys.argv[1])
        if not pasta.is_dir():
            print(f"Pasta inválida: {pasta}")
            sys.exit(1)
        if sys.stdout is None:  # executável sem console (--windowed)
            sys.stdout = open(os.devnull, "w", encoding="utf-8")
        r = converter_pasta(pasta, "--sem-subpastas" not in sys.argv, print, "--manter-imagens" not in sys.argv)
        print(
            f"Convertidos: {r.convertidos} | Na Lixeira: {r.excluidos} | "
            f"Ignorados: {r.ignorados} | Erros: {r.erros}"
        )
        sys.exit(1 if r.erros else 0)
    root = Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
