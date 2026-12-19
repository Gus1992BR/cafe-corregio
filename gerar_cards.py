"""Gera as artes de compartilhamento do Café da semana a partir de resumo.json.

- og-semana.png (1200x630): a capa que aparece quando alguém manda o link do site.
- status-semana.png (1080x1920): a arte vertical para postar no Status do WhatsApp.
Também atualiza as tags de compartilhamento (og:*) do index.html.

Uso: python3 gerar_cards.py   (precisa do Pillow)
"""
import json
import re
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

BASE = Path(__file__).resolve().parent
F = BASE / "fontes"
SITE = "https://gus1992br.github.io/cafe-corregio/"

INK = (2, 37, 74)
ACCENT = (42, 183, 171)
GROUND = (243, 248, 249)
WHITE = (255, 255, 255)
SOFT = (196, 212, 226)
PANEL = (13, 54, 98)
UP = (110, 222, 170)
DOWN = (255, 150, 140)
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]


def fonte(nome, tam):
    return ImageFont.truetype(str(F / nome), tam)


SERIF = "SourceSerif4Display-Semibold.otf"
SERIF_R = "SourceSerif4-Regular.otf"


def quebrar(draw, texto, font, largura):
    linhas, atual = [], ""
    for palavra in texto.split():
        teste = (atual + " " + palavra).strip()
        if draw.textlength(teste, font=font) <= largura:
            atual = teste
        else:
            if atual:
                linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    return linhas


def caber(draw, texto, nome, largura, max_linhas, tam, minimo):
    """Diminui a fonte até o texto caber em max_linhas."""
    while tam >= minimo:
        f = fonte(nome, tam)
        linhas = quebrar(draw, texto, f, largura)
        if len(linhas) <= max_linhas:
            return f, linhas
        tam -= 4
    f = fonte(nome, minimo)
    linhas = quebrar(draw, texto, f, largura)[:max_linhas]
    linhas[-1] = linhas[-1].rstrip(".,;:") + "…"
    return f, linhas


def cor_nota(nota):
    n = nota.strip()
    if n.startswith("-") or n.startswith("▼"):
        return DOWN
    if n.startswith("+") or n.startswith("▲"):
        return UP
    return SOFT


def xicara(img, x, y, tam, fundo=WHITE):
    """Logo (xícara) dentro de um círculo claro."""
    d = ImageDraw.Draw(img)
    d.ellipse([x, y, x + tam, y + tam], fill=fundo)
    logo = Image.open(BASE / "logo-icone.png").convert("RGBA")
    m = int(tam * 0.78)
    logo = logo.resize((m, m), Image.LANCZOS)
    img.paste(logo, (x + (tam - m) // 2, y + (tam - m) // 2), logo)


def data_extenso(iso):
    a, m, d = (int(p) for p in iso.split("-"))
    return f"{d} de {MESES[m - 1]} de {a}"


def card_og(r):
    W, H = 1200, 630
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 10], fill=ACCENT)
    xicara(img, 64, 52, 76)
    d.text((160, 60), "Café Corregio", font=fonte(SERIF, 38), fill=WHITE)
    d.text((162, 106), "CAFÉ DA SEMANA · " + data_extenso(r["atualizadoEm"]).upper(),
           font=fonte("Inter-SemiBold.otf", 19), fill=ACCENT)

    chamada = r.get("chamada") or r["titulo"]
    f, linhas = caber(d, chamada, SERIF, W - 128, 3, 64, 44)
    y = 190
    for ln in linhas:
        d.text((64, y), ln, font=f, fill=WHITE)
        y += int(f.size * 1.16)

    cart = r.get("cartoes", [])[:3]
    if cart:
        gap, x0, yb, hb = 20, 64, 452, 128
        wb = (W - 128 - gap * (len(cart) - 1)) // len(cart)
        for i, c in enumerate(cart):
            x = x0 + i * (wb + gap)
            d.rounded_rectangle([x, yb, x + wb, yb + hb], radius=16, fill=PANEL)
            d.text((x + 24, yb + 18), c["rotulo"], font=fonte("Inter-SemiBold.otf", 18), fill=SOFT)
            d.text((x + 24, yb + 44), c["valor"], font=fonte("Inter-Bold.otf", 40), fill=WHITE)
            d.text((x + 24, yb + 92), c.get("nota", ""), font=fonte("Inter-Medium.otf", 19),
                   fill=cor_nota(c.get("nota", "")))
    return img


def card_status(r):
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    M = 84
    d.rectangle([0, 0, W, 14], fill=ACCENT)

    xicara(img, M, 120, 112)
    d.text((M + 140, 128), "Café Corregio", font=fonte(SERIF, 52), fill=WHITE)
    d.text((M + 142, 194), "INVESTIMENTOS", font=fonte("Inter-Medium.otf", 22), fill=SOFT)

    y = 330
    etiqueta = "CAFÉ DA SEMANA"
    fe = fonte("Inter-Bold.otf", 26)
    we = d.textlength(etiqueta, font=fe)
    d.rounded_rectangle([M, y, M + we + 48, y + 56], radius=28, fill=ACCENT)
    d.text((M + 24, y + 13), etiqueta, font=fe, fill=INK)
    d.text((M, y + 82), data_extenso(r["atualizadoEm"]), font=fonte("Inter-Medium.otf", 30), fill=SOFT)

    chamada = r.get("chamada") or r["titulo"]
    f, linhas = caber(d, chamada, SERIF, W - 2 * M, 5, 96, 64)
    y = 530
    for ln in linhas:
        d.text((M, y), ln, font=f, fill=WHITE)
        y += int(f.size * 1.14)

    y = max(y + 60, 1000)
    for c in r.get("cartoes", [])[:3]:
        d.rounded_rectangle([M, y, W - M, y + 150], radius=22, fill=PANEL)
        d.text((M + 36, y + 30), c["rotulo"], font=fonte("Inter-SemiBold.otf", 26), fill=SOFT)
        d.text((M + 36, y + 66), c["valor"], font=fonte("Inter-Bold.otf", 58), fill=WHITE)
        fn = fonte("Inter-SemiBold.otf", 32)
        nota = c.get("nota", "")
        d.text((W - M - 36 - d.textlength(nota, font=fn), y + 84), nota, font=fn, fill=cor_nota(nota))
        y += 174

    yb = 1590
    d.rounded_rectangle([M, yb, W - M, yb + 120], radius=60, fill=WHITE)
    cta = "Leia o Café completo  →"
    fc = fonte("Inter-Bold.otf", 40)
    d.text(((W - d.textlength(cta, font=fc)) / 2, yb + 36), cta, font=fc, fill=INK)
    fu = fonte("Inter-SemiBold.otf", 30)
    url = SITE.replace("https://", "").rstrip("/")
    d.text(((W - d.textlength(url, font=fu)) / 2, 1756), url, font=fu, fill=ACCENT)
    fs = fonte("Inter-Medium.otf", 24)
    for i, ln in enumerate(["Gustavo Corregio · Assessor de investimentos",
                            "Conteúdo informativo, sem recomendação de investimento."]):
        d.text(((W - d.textlength(ln, font=fs)) / 2, 1818 + i * 36), ln, font=fs, fill=SOFT)
    return img


def atualizar_meta(r, versao):
    p = BASE / "index.html"
    html = p.read_text(encoding="utf-8")
    titulo = "Café da semana: " + (r.get("chamada") or r["titulo"])
    texto = r.get("texto", "")
    desc = texto.split(". ")[0].rstrip(".") + "." if texto else ""
    trocas = {
        r'<meta property="og:title" content="[^"]*">': f'<meta property="og:title" content="{esc(titulo)}">',
        r'<meta property="og:description" content="[^"]*">': f'<meta property="og:description" content="{esc(desc)}">',
        r'<meta property="og:image" content="[^"]*">': f'<meta property="og:image" content="{SITE}og-semana.png?v={versao}">',
    }
    for padrao, novo in trocas.items():
        html, n = re.subn(padrao, novo, html, count=1)
        if n != 1:
            raise SystemExit(f"Tag não encontrada no index.html: {padrao}")
    p.write_text(html, encoding="utf-8")


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


def main():
    r = json.loads((BASE / "resumo.json").read_text(encoding="utf-8"))
    versao = r.get("atualizadoEm", date.today().isoformat()).replace("-", "")
    card_og(r).save(BASE / "og-semana.png")
    card_status(r).save(BASE / "status-semana.png")
    atualizar_meta(r, versao)
    print("Artes geradas:", "og-semana.png", "status-semana.png", "| versão", versao)


if __name__ == "__main__":
    main()
