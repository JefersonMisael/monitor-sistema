"""
Monitor de Sistema em formato Overlay (estilo medidor de FPS de jogos)
Fica sempre por cima das outras janelas, sem borda, no canto da tela.

Requisitos:
    pip3 install psutil --break-system-packages
    (tkinter já vem com o Python, mas se faltar: sudo apt install python3-tk)

Como executar:
    python3 monitor_overlay.py

Para fechar: clique no "X" que aparece no canto da janelinha,
ou feche o processo no terminal com Ctrl + C.

Para arrastar a janela para outro lugar da tela: clique e arraste com o mouse.
"""

import tkinter as tk
import psutil
from collections import deque

# ---------- Configurações ----------
LARGURA = 220
ALTURA = 150
ATUALIZAR_MS = 700          # intervalo de atualização (quanto menor, mais "ao vivo")
HISTORICO_TAMANHO = 40       # quantos pontos o gráfico guarda
COR_FUNDO = "#101010"
COR_CPU = "#00e676"          # verde
COR_RAM = "#40c4ff"          # azul
COR_TEXTO = "#ffffff"
TRANSPARENCIA = 0.85         # 0 (invisível) a 1 (opaco). Depende do compositor do LXQt.


class OverlayMonitor:
    def __init__(self, root):
        self.root = root
        self.historico_cpu = deque([0] * HISTORICO_TAMANHO, maxlen=HISTORICO_TAMANHO)
        self.historico_ram = deque([0] * HISTORICO_TAMANHO, maxlen=HISTORICO_TAMANHO)

        self._configurar_janela()
        self._montar_widgets()
        self._habilitar_arrastar()
        self._atualizar()

    def _configurar_janela(self):
        self.root.title("Monitor")
        self.root.geometry(f"{LARGURA}x{ALTURA}+40+40")   # tamanho + posição inicial
        self.root.overrideredirect(True)      # remove bordas/título da janela
        self.root.attributes("-topmost", True)  # sempre por cima
        try:
            self.root.attributes("-alpha", TRANSPARENCIA)  # transparência (precisa de compositor)
        except tk.TclError:
            pass
        self.root.configure(bg=COR_FUNDO)

    def _montar_widgets(self):
        self.label_cpu = tk.Label(
            self.root, text="CPU: 0%", fg=COR_CPU, bg=COR_FUNDO,
            font=("DejaVu Sans Mono", 11, "bold"), anchor="w"
        )
        self.label_cpu.pack(fill="x", padx=8, pady=(8, 0))

        self.canvas_cpu = tk.Canvas(self.root, height=30, bg=COR_FUNDO, highlightthickness=0)
        self.canvas_cpu.pack(fill="x", padx=8)

        self.label_ram = tk.Label(
            self.root, text="RAM: 0%", fg=COR_RAM, bg=COR_FUNDO,
            font=("DejaVu Sans Mono", 11, "bold"), anchor="w"
        )
        self.label_ram.pack(fill="x", padx=8, pady=(8, 0))

        self.canvas_ram = tk.Canvas(self.root, height=30, bg=COR_FUNDO, highlightthickness=0)
        self.canvas_ram.pack(fill="x", padx=8)

        # botão discreto de fechar, no canto
        botao_fechar = tk.Label(
            self.root, text="x", fg="#888888", bg=COR_FUNDO,
            font=("DejaVu Sans", 9, "bold"), cursor="hand2"
        )
        botao_fechar.place(x=LARGURA - 22, y=4)
        botao_fechar.bind("<Button-1>", lambda e: self.root.destroy())

    def _habilitar_arrastar(self):
        # permite clicar em qualquer parte e arrastar a janela
        self.root.bind("<ButtonPress-1>", self._iniciar_arrasto)
        self.root.bind("<B1-Motion>", self._arrastando)

    def _iniciar_arrasto(self, evento):
        self._x = evento.x
        self._y = evento.y

    def _arrastando(self, evento):
        x = self.root.winfo_pointerx() - self._x
        y = self.root.winfo_pointery() - self._y
        self.root.geometry(f"+{x}+{y}")

    def _desenhar_grafico(self, canvas, historico, cor):
        canvas.delete("all")
        largura = canvas.winfo_width() or (LARGURA - 16)
        altura = int(canvas["height"])
        passo = largura / (HISTORICO_TAMANHO - 1)

        pontos = []
        for i, valor in enumerate(historico):
            x = i * passo
            y = altura - (valor / 100 * altura)
            pontos.extend([x, y])

        if len(pontos) >= 4:
            canvas.create_line(*pontos, fill=cor, width=2, smooth=True)

    def _atualizar(self):
        cpu = psutil.cpu_percent(interval=None)
        ram = psutil.virtual_memory().percent

        self.historico_cpu.append(cpu)
        self.historico_ram.append(ram)

        self.label_cpu.config(text=f"CPU: {cpu:.0f}%")
        self.label_ram.config(text=f"RAM: {ram:.0f}%")

        self._desenhar_grafico(self.canvas_cpu, self.historico_cpu, COR_CPU)
        self._desenhar_grafico(self.canvas_ram, self.historico_ram, COR_RAM)

        # agenda a próxima atualização (sem recriar a janela, por isso não pisca)
        self.root.after(ATUALIZAR_MS, self._atualizar)


if __name__ == "__main__":
    janela = tk.Tk()
    app = OverlayMonitor(janela)
    janela.mainloop()
