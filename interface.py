import math
import queue
import threading
import time
import tkinter as tk


TAMANHO_ORBE = 220
ALTURA_LEGENDA = 80
COR_TRANSPARENTE = "#010101"
LIMITE_LEGENDA = 100

CORES = {
    "ouvindo": "#2ecc71",
    "pensando": "#f1c40f",
    "falando": "#3498db",
}

VELOCIDADES = {
    "ouvindo": 0.08,
    "pensando": 0.25,
    "falando": 0.15,
}


class Orbe:
    """Janela com um orbe pulsante que mostra o estado do Claudinho."""

    def __init__(self):
        self.fila = queue.Queue()
        self.estado = None
        self.legenda = ""
        self.fase = 0.0

        self.janela = tk.Tk()
        self.janela.overrideredirect(True)
        self.janela.attributes("-topmost", True)
        self.janela.attributes("-transparentcolor", COR_TRANSPARENTE)
        self.janela.configure(bg=COR_TRANSPARENTE)

        largura_total = TAMANHO_ORBE
        altura_total = TAMANHO_ORBE + ALTURA_LEGENDA
        x = self.janela.winfo_screenwidth() - largura_total - 30
        y = self.janela.winfo_screenheight() - altura_total - 60
        self.janela.geometry(f"{largura_total}x{altura_total}+{x}+{y}")

        self.tela = tk.Canvas(
            self.janela,
            width=largura_total,
            height=altura_total,
            bg=COR_TRANSPARENTE,
            highlightthickness=0,
        )
        self.tela.pack()

        self.janela.withdraw()

        self._verificar_fila()
        self._animar()

    # ---------- Métodos que podem ser chamados de qualquer thread ----------

    def mostrar(self, estado, legenda=""):
        """Pede para mostrar o orbe num estado, com uma legenda opcional."""
        self.fila.put(("mostrar", estado, legenda))

    def esconder(self):
        """Pede para esconder o orbe."""
        self.fila.put(("esconder", None, ""))

    def fechar(self):
        """Pede para fechar a janela e encerrar o loop."""
        self.fila.put(("fechar", None, ""))

    # ---------- Métodos thread da janela ----------

    def iniciar(self):
        """Inicia o loop da janela. O programa fica preso aqui até a janela fechar."""
        self.janela.mainloop()
        self.janela.destroy()

    def _verificar_fila(self):
        """Aplica os pedidos que chegaram pela fila. Roda a cada 50 milissegundos."""
        while not self.fila.empty():
            acao, estado, legenda = self.fila.get_nowait()
            if acao == "mostrar":
                self.estado = estado
                self.legenda = legenda
                self.janela.deiconify()
            elif acao == "esconder":
                self.estado = None
                self.janela.withdraw()
            elif acao == "fechar":
                self.janela.quit()
                return

        self.janela.after(50, self._verificar_fila)

    def _animar(self):
        """Redesenha o orbe pulsando. Roda a cada 30 milissegundos."""
        self.tela.delete("all")

        if self.estado is not None:
            self.fase += VELOCIDADES[self.estado]
            pulso = math.sin(self.fase)
            cor = CORES[self.estado]
            centro = TAMANHO_ORBE / 2

            raio_anel = 80 + 10 * pulso
            self.tela.create_oval(
                centro - raio_anel, centro - raio_anel,
                centro + raio_anel, centro + raio_anel,
                outline=cor, width=3,
            )

            raio_orbe = 60 + 6 * pulso
            self.tela.create_oval(
                centro - raio_orbe, centro - raio_orbe,
                centro + raio_orbe, centro + raio_orbe,
                fill=cor, outline="",
            )

            if self.legenda:
                texto = self.legenda
                if len(texto) > LIMITE_LEGENDA:
                    texto = texto[:LIMITE_LEGENDA] + "..."

                self.tela.create_rectangle(
                    5, TAMANHO_ORBE + 5,
                    TAMANHO_ORBE - 5, TAMANHO_ORBE + ALTURA_LEGENDA - 5,
                    fill="#1e1e1e", outline="",
                )
                self.tela.create_text(
                    centro, TAMANHO_ORBE + ALTURA_LEGENDA / 2,
                    text=texto, fill="white",
                    width=TAMANHO_ORBE - 20,
                    font=("Segoe UI", 10, "bold"),
                )

        self.janela.after(30, self._animar)


# ---------- Demonstração ----------

def demonstracao(orbe):
    """Passa pelos estados sozinha, simulando o Claudinho, para testar o visual."""
    time.sleep(1)
    orbe.mostrar("ouvindo", "Sim?")
    time.sleep(3)
    orbe.mostrar("pensando", "Deixa eu pensar...")
    time.sleep(3)
    orbe.mostrar("falando", "A capital da Noruega é Oslo, uma cidade cercada por fiordes e florestas.")
    time.sleep(4)
    orbe.esconder()
    time.sleep(2)
    orbe.fechar()


if __name__ == "__main__":
    orbe = Orbe()
    threading.Thread(target=demonstracao, args=(orbe,), daemon=True).start()
    orbe.iniciar()