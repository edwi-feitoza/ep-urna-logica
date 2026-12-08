"""Primitivas de formatação de texto.

Tudo aqui é função pura: recebe dados, devolve linhas de texto. Nenhuma lê ou
escreve no terminal, o que permite testar cada tela sem sessão interativa.

O terminal e tratado como uma grade de caracteres de largura fixa. Textos longos
são quebrados em palavras, nunca no meio de um acento.
"""

from __future__ import annotations

import re
from typing import Iterable, Sequence

LARGURA_PADRAO = 78

# Sequencias de escape ANSI, para medir o comprimento visivel de um texto
# colorido: `len()` contaria os codigos como caracteres.
_ANSI = re.compile(r"\x1b\[[0-9;]*m")


def largura_visivel(texto: str) -> int:
    """Comprimento do texto desconsiderando códigos de cor."""
    return len(_ANSI.sub("", texto))


def encurtar(texto: str, largura: int, reticencias: str = "...") -> str:
    """Corta o texto para caber na largura, com reticências se precisar."""
    if largura <= 0:
        return ""
    if len(texto) <= largura:
        return texto
    if largura <= len(reticencias):
        return texto[:largura]
    return texto[: largura - len(reticencias)] + reticencias


def quebrar(texto: str, largura: int = LARGURA_PADRAO) -> list[str]:
    """Quebra um paragrafo em linhas de no máximo `largura` colunas.

    Respeita quebras de linha explicitas do texto de entrada. Palavras maiores
    que a largura são cortadas, para que nada estoure a margem.
    """
    if largura < 1:
        raise ValueError("largura precisa ser >= 1")

    linhas: list[str] = []
    for paragrafo in str(texto).split("\n"):
        if not paragrafo.strip():
            linhas.append("")
            continue
        atual = ""
        for palavra in paragrafo.split():
            while len(palavra) > largura:
                if atual:
                    linhas.append(atual)
                    atual = ""
                linhas.append(palavra[:largura])
                palavra = palavra[largura:]
            if not atual:
                atual = palavra
            elif len(atual) + 1 + len(palavra) <= largura:
                atual += " " + palavra
            else:
                linhas.append(atual)
                atual = palavra
        if atual:
            linhas.append(atual)
    return linhas or [""]


def paragrafo(texto: str, largura: int = LARGURA_PADRAO, recuo: int = 0) -> list[str]:
    """Quebra o texto e aplica recuo em todas as linhas."""
    prefixo = " " * recuo
    return [prefixo + linha if linha else "" for linha in quebrar(texto, largura - recuo)]


def centralizar(texto: str, largura: int = LARGURA_PADRAO) -> str:
    """Centraliza o texto na largura, considerando o comprimento visível."""
    espaco = max(0, largura - largura_visivel(texto))
    esquerda = espaco // 2
    return " " * esquerda + texto


def caixa(
    titulo: str,
    linhas: Iterable[str] = (),
    *,
    largura: int = LARGURA_PADRAO,
    borda: str = "unica",
) -> list[str]:
    """Desenha uma caixa com titulo e linhas de conteúdo.

    `borda="única"` usa caracteres de desenho; `borda="ascii"` usa +,-,| para
    terminais que não exibem Unicode corretamente.
    """
    if borda == "ascii":
        canto_e, canto_d, base_e, base_d, horiz, vert = "+", "+", "+", "+", "-", "|"
    else:
        canto_e, canto_d, base_e, base_d, horiz, vert = (
            "\u250c", "\u2510", "\u2514", "\u2518", "\u2500", "\u2502"
        )

    conteudo = list(linhas)
    interno = largura - 2

    saida = [canto_e + horiz * interno + canto_d]
    if titulo:
        titulo_txt = encurtar(f" {titulo} ", interno)
        sobra = interno - largura_visivel(titulo_txt)
        saida.append(vert + titulo_txt + horiz * sobra + vert)
        saida.append(vert + horiz * interno + vert)
    util = interno - 2  # recuo de uma coluna de cada lado
    for linha in conteudo:
        texto = linha
        if largura_visivel(texto) > util:
            texto = encurtar(texto, util)
        visivel = largura_visivel(texto)
        saida.append(vert + " " + texto + " " * (util - visivel) + " " + vert)
    saida.append(base_e + horiz * interno + base_d)
    return saida


def tabela(
    cabecalho: Sequence[str],
    linhas: Sequence[Sequence[str]],
    *,
    largura: int = LARGURA_PADRAO,
    alinhamentos: Sequence[str] | None = None,
    separador: str = "  ",
    recuo: int = 0,
) -> list[str]:
    """Tabela de colunas alinhadas, com cabeçalho sublinhado.

    As larguras são calculadas a partir do conteúdo. Se a soma estourar a
    largura disponível, a última coluna absorve o excedente (e e truncada).
    """
    if not cabecalho:
        return []
    colunas = len(cabecalho)
    alinhamentos = list(alinhamentos or ["<"] * colunas)
    if len(alinhamentos) != colunas:
        raise ValueError("alinhamentos precisa ter o mesmo tamanho do cabeçalho")

    corpo = [list(map(str, linha)) + [""] * (colunas - len(linha)) for linha in linhas]
    larguras = [largura_visivel(str(c)) for c in cabecalho]
    for linha in corpo:
        for i, celula in enumerate(linha[:colunas]):
            larguras[i] = max(larguras[i], len(celula))

    disponivel = largura - len(separador) * (colunas - 1)
    excedente = sum(larguras) - disponivel
    if excedente > 0:
        for i in range(colunas - 1, -1, -1):
            if excedente <= 0:
                break
            corte = min(excedente, max(0, larguras[i] - 4))
            larguras[i] -= corte
            excedente -= corte

    # Converte nomes curtos de alinhamento para a especificacao de formato do
    # Python: 'r' -> '>', 'l' -> '<', 'c' -> '^'.
    simbolos = {"r": ">", "d": ">", "l": "<", "e": "<", "<": "<", ">": ">", "^": "^", "c": "^"}
    simbolos = [simbolos.get(a, "<") for a in alinhamentos]

    def formatar(celulas: Sequence[str]) -> str:
        partes = []
        for i, celula in enumerate(celulas[:colunas]):
            conteudo = encurtar(str(celula), larguras[i])
            partes.append(f"{conteudo:{simbolos[i]}{larguras[i]}}")
        return separador.join(partes).rstrip()

    saida = [formatar(cabecalho)]
    saida.append("-" * min(largura, len(saida[0])))
    saida.extend(formatar(linha) for linha in corpo)
    if recuo:
        prefixo = " " * recuo
        saida = [prefixo + linha for linha in saida]
    return saida


def barra(valor: int, total: int, largura: int = 16, cheio: str = "#", vazio: str = ".") -> str:
    """Barra de progresso em texto, para energia e etapas."""
    if total <= 0:
        return vazio * largura
    proporcao = max(0.0, min(1.0, valor / total))
    preenchido = round(proporcao * largura)
    return cheio * preenchido + vazio * (largura - preenchido)


def lista_marcada(itens: Iterable[str], marcador: str = "-", recuo: int = 2) -> list[str]:
    """Lista simples, uma linha por item, sem quebra."""
    prefixo = " " * recuo
    return [f"{prefixo}{marcador} {item}" for item in itens]


def itens_marcados(
    itens: Iterable[str],
    *,
    largura: int = LARGURA_PADRAO,
    marcador: str = "-",
    recuo: int = 2,
) -> list[str]:
    """Lista com recuo pendente: as linhas seguintes alinham sob o texto do item.

    Sem isso, um item longo volta para a coluna zero e a lista perde a leitura.
    """
    prefixo = " " * recuo
    inicio = f"{prefixo}{marcador} "
    alinhamento = " " * len(inicio)
    saida: list[str] = []
    for item in itens:
        linhas = quebrar(item, max(1, largura - len(inicio)))
        saida.append(inicio + linhas[0])
        for linha in linhas[1:]:
            saida.append(alinhamento + linha)
    return saida


def regua(largura: int = LARGURA_PADRAO, caractere: str = "\u2500") -> str:
    return caractere * largura


def plural(quantidade: int, singular: str, plural_: str | None = None) -> str:
    """Concorda o substantivo com a quantidade: `1 estado`, `2 estados`."""
    return singular if quantidade == 1 else (plural_ or singular + "s")
