"""Jogo da Forca com interface gráfica (tkinter)."""
import random
import tkinter as tk
import unicodedata

PALAVRAS = {
    "Animais": ["ONÇA", "JACARÉ", "TUCANO", "CAPIVARA", "PREGUIÇA", "ARIRANHA"],
    "Frutas": ["AÇAÍ", "CUPUAÇU", "TUCUMÃ", "GRAVIOLA", "MARACUJÁ", "ABACAXI"],
    "Tecnologia": ["ALGORITMO", "SERVIDOR", "VARIÁVEL", "TECLADO", "COMPILADOR", "PYTHON"],
    "Países": ["BRASIL", "JAPÃO", "CANADÁ", "PORTUGAL", "MÉXICO", "ARGENTINA"],
}
MAX_ERROS = 6

# Cores: pôr do sol neon
TOPO, BASE = (36, 11, 84), (214, 51, 108)
PAINEL, BRANCO, AMARELO = "#1b0f45", "#ffffff", "#ffd60a"
CIANO, VERDE, VERMELHO, APAGADO = "#00e5ff", "#22c55e", "#ef233c", "#6b5b95"
FESTA = [AMARELO, CIANO, VERDE, "#ff5ca8", "#ff8c42", BRANCO]
L, A = 700, 690


def sem_acento(texto):
    """'Ç' vira 'C', 'Ã' vira 'A' etc."""
    decomposto = unicodedata.normalize("NFD", texto)
    return "".join(c for c in decomposto if unicodedata.category(c) != "Mn")


class Forca:
    def __init__(self, janela):
        janela.title("Jogo da Forca")
        self.tela = tk.Canvas(janela, width=L, height=A, highlightthickness=0)
        self.tela.pack(fill="both", expand=True)
        self.f = 1  # fator de ampliação

        # Abre maximizada; F11 alterna tela cheia e Esc sai dela
        try:
            janela.state("zoomed")  # Windows
        except tk.TclError:
            try:
                janela.attributes("-zoomed", True)  # Linux
            except tk.TclError:
                janela.geometry(f"{janela.winfo_screenwidth()}x{janela.winfo_screenheight()}+0+0")
        janela.bind("<F11>", lambda _: janela.attributes(
            "-fullscreen", not janela.attributes("-fullscreen")))
        janela.bind("<Escape>", lambda _: janela.attributes("-fullscreen", False))
        self.vitorias = self.derrotas = self.rodada = 0
        janela.bind("<Key>", self.tecla_pressionada)
        self.novo_jogo()
        self.tela.bind("<Configure>", lambda _: self.desenhar())

    # ---------- desenho ----------
    def caixa(self, x1, y1, x2, y2, r=16, **opcoes):
        """Retângulo com cantos arredondados."""
        p = [x1+r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y2-r, x2, y2, x2-r, y2,
             x1+r, y2, x1, y2, x1, y2-r, x1, y1+r, x1, y1]
        return self.tela.create_polygon(p, smooth=True, **opcoes)

    def texto(self, x, y, texto, tamanho, cor=BRANCO, **opcoes):
        return self.tela.create_text(x, y, text=texto, fill=cor,
                                     font=("Arial", max(7, int(tamanho * self.f)), "bold"), **opcoes)

    def botao(self, tag, x1, y1, x2, y2, rotulo, cor, comando=None):
        fundo = self.caixa(x1, y1, x2, y2, 12, fill=cor, outline="", width=3, tags=tag)
        self.texto((x1+x2)/2, (y1+y2)/2, rotulo, 15, PAINEL, tags=tag)
        if comando:
            t = self.tela
            t.tag_bind(tag, "<Button-1>", lambda _: comando())
            t.tag_bind(tag, "<Enter>", lambda _: (t.itemconfig(fundo, outline=BRANCO),
                                                 t.config(cursor="hand2")))
            t.tag_bind(tag, "<Leave>", lambda _: (t.itemconfig(fundo, outline=""),
                                                 t.config(cursor="")))

    def desenhar(self):
        t = self.tela
        t.delete("all")

        # Tamanho atual da janela e ampliação proporcional
        largura, altura = t.winfo_width(), t.winfo_height()
        if largura <= 1:
            largura, altura = L, A
        self.f = min(largura / L, altura / A)

        # Fundo em degradê
        for y in range(0, altura, 3):
            cor = "#%02x%02x%02x" % tuple(int(a + (b-a)*y/altura) for a, b in zip(TOPO, BASE))
            t.create_rectangle(0, y, largura, y+3, fill=cor, outline="", tags="fundo")

        # Título com sombra e placar
        self.texto(354, 46, "JOGO DA FORCA", 34, "#ff2e93")
        self.texto(350, 42, "JOGO DA FORCA", 34, AMARELO)
        self.texto(350, 88, f"🏆 Vitórias: {self.vitorias}     💀 Derrotas: {self.derrotas}", 13)

        # Forca e boneco
        self.caixa(40, 110, 340, 390, 28, fill=PAINEL, outline=CIANO, width=3)
        madeira = {"fill": "#ff8c42", "width": 9, "capstyle": tk.ROUND}
        for linha in [(80, 360, 220, 360), (115, 360, 115, 140),
                      (115, 140, 240, 140), (115, 180, 155, 140)]:
            t.create_line(*linha, **madeira)
        t.create_line(240, 140, 240, 170, fill=AMARELO, width=4)

        corpo = {"width": 7, "capstyle": tk.ROUND, "tags": "boneco"}
        if self.erros >= 1:
            t.create_oval(215, 170, 265, 220, outline=CIANO, width=6, tags="boneco")
            rosto = "x  x" if self.erros == MAX_ERROS else "•  •"
            self.texto(240, 190, rosto, 11, tags="boneco")
        membros = [(240, 220, 240, 285), (240, 235, 205, 265), (240, 235, 275, 265),
                   (240, 285, 212, 335), (240, 285, 268, 335)]
        for membro in membros[:max(self.erros - 1, 0)]:
            t.create_line(*membro, fill=CIANO, **corpo)

        # Painel lateral: dica, vidas e mensagem
        self.caixa(370, 110, 660, 390, 28, fill=PAINEL, outline="#ff5ca8", width=3)
        self.texto(515, 145, "DICA", 12, CIANO)
        self.texto(515, 178, self.tema, 24, AMARELO)
        for i in range(MAX_ERROS):
            viva = i < MAX_ERROS - self.erros
            self.texto(415 + i*40, 240, "♥" if viva else "♡", 30,
                       "#ff3366" if viva else APAGADO)
        self.texto(515, 320, self.mensagem, 17, width=260, justify="center")

        # Palavra em blocos
        inicio = 350 - len(self.palavra) * 30
        for i, c in enumerate(self.palavra):
            x = inicio + i*60 + 4
            achou = sem_acento(c) in self.letras
            self.caixa(x, 408, x+52, 468, 12,
                       fill=AMARELO if achou else BRANCO if self.acabou else PAINEL,
                       outline=BRANCO, width=2)
            if achou or self.acabou:
                self.texto(x+26, 438, c, 24, PAINEL)

        # Teclado
        for i, letra in enumerate("ABCDEFGHIJKLMNOPQRSTUVWXYZ"):
            x, y = 46 + (i % 9)*68, 485 + (i // 9)*54
            if letra not in self.letras:
                cor = CIANO
            else:
                cor = VERDE if letra in sem_acento(self.palavra) else VERMELHO
            comando = None if letra in self.letras or self.acabou else (
                lambda l=letra: self.jogar(l))
            self.botao("tecla" + letra, x, y, x+60, y+46, letra, cor, comando)

        self.botao("novo", 240, 648, 460, 682, "▶ Nova palavra", AMARELO, self.novo_jogo)

        # Amplia e centraliza tudo, menos o fundo
        dx, dy = (largura - L*self.f) / 2, (altura - A*self.f) / 2
        for item in t.find_all():
            if "fundo" not in t.gettags(item):
                t.scale(item, 0, 0, self.f, self.f)
                t.move(item, dx, dy)
                t.itemconfig(item, width=float(t.itemcget(item, "width")) * self.f)

    # ---------- animações ----------
    def tremer(self, rodada, passos=(10, -20, 20, -20, 10)):
        if passos and rodada == self.rodada:
            self.tela.move("boneco", passos[0], 0)
            self.tela.after(45, self.tremer, rodada, passos[1:])

    def confete(self, rodada, pecas=None, quadro=0):
        if rodada != self.rodada:
            return
        if pecas is None:
            pecas = []
            for _ in range(110):
                x, y = random.randint(0, self.tela.winfo_width()), random.randint(-400, 0)
                p = self.tela.create_rectangle(x, y, x+8, y+12, outline="",
                                               fill=random.choice(FESTA))
                pecas.append((p, random.randint(-2, 2), random.randint(6, 12) * max(1, self.f)))
        for p, dx, dy in pecas:
            self.tela.move(p, dx, dy)
        if quadro < 190:
            self.tela.after(30, self.confete, rodada, pecas, quadro + 1)

    # ---------- regras ----------
    def novo_jogo(self):
        self.rodada += 1
        self.tema = random.choice(list(PALAVRAS))
        self.palavra = random.choice(PALAVRAS[self.tema])
        self.letras = set()
        self.erros = 0
        self.acabou = False
        self.mensagem = "Clique ou digite uma letra"
        self.tela.config(cursor="")
        self.desenhar()

    def tecla_pressionada(self, evento):
        if evento.keysym == "Return":
            self.novo_jogo()
        else:
            self.jogar(sem_acento(evento.char.upper()))

    def jogar(self, letra):
        alfabeto = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        if self.acabou or len(letra) != 1 or letra not in alfabeto or letra in self.letras:
            return
        self.letras.add(letra)
        alvo = sem_acento(self.palavra)
        errou = letra not in alvo
        if errou:
            self.erros += 1
            self.mensagem = "Ops, essa não tem!"
        else:
            self.mensagem = "Boa! Acertou!"

        venceu = set(alvo) <= self.letras
        if venceu:
            self.acabou = True
            self.vitorias += 1
            self.mensagem = "🎉 VOCÊ VENCEU! 🎉"
        elif self.erros == MAX_ERROS:
            self.acabou = True
            self.derrotas += 1
            self.mensagem = "Fim de jogo! Veja a palavra."

        self.tela.config(cursor="")
        self.desenhar()
        if venceu:
            self.confete(self.rodada)
        elif errou:
            self.tremer(self.rodada)


if __name__ == "__main__":
    raiz = tk.Tk()
    Forca(raiz)
    raiz.mainloop()