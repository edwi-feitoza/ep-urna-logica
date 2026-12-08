"""Console: entrada e saida do terminal, com cor opcional.

A classe isola o jogo do terminal de verdade. `Console` recebe funções de leitura
e escrita, o que permite rodar os testes com entrada roteirizada, sem sessão
interativa e sem depender de um TTY.

Cor nunca é obrigatória: `cor="auto"` desliga as cores quando a saida não é um
terminal ou quando a variável de ambiente `NO_COLOR` está definida.
"""

from __future__ import annotations

import os
import sys
from typing import Callable, Iterable, Sequence

from . import texto

# Codigos ANSI. Negrito e cores basicas, disponiveis em qualquer terminal moderno.
_NEGRITO = "\x1b[1m"
_RESET = "\x1b[0m"
_VERDE = "\x1b[32m"
_AMARELO = "\x1b[33m"
_VERMELHO = "\x1b[31m"
_CIANO = "\x1b[36m"
_CINZA = "\x1b[90m"
_AZUL = "\x1b[34m"

CORES = {
    "titulo": _CIANO,
    "ok": _VERDE,
    "aviso": _AMARELO,
    "erro": _VERMELHO,
    "sucesso": f"{_NEGRITO}{_VERDE}",
    "fraco": _CINZA,
    "destaque": f"{_NEGRITO}{_AZUL}",
    "negrito": _NEGRITO,
}


class Console:
    """Saida e entrada do jogo, com cor opcional e entrada substituível."""

    __slots__ = ("_escrever", "_ler", "_cor", "_largura", "_eof")

    def __init__(
        self,
        *,
        escrever: Callable[[str], None] | None = None,
        ler: Callable[[str], str] | None = None,
        cor: str | bool = "auto",
        largura: int = texto.LARGURA_PADRAO,
    ) -> None:
        self._escrever = escrever or (lambda s: print(s))
        self._ler = ler or input
        self._cor = self._resolver_cor(cor)
        self._largura = largura
        self._eof = False

    @staticmethod
    def _resolver_cor(cor: str | bool) -> bool:
        if cor is True:
            return True
        if cor is False:
            return False
        if os.environ.get("NO_COLOR"):
            return False
        try:
            return sys.stdout.isatty()
        except (AttributeError, ValueError):
            return False

    # ------------------------------------------------------------ propriedades

    @property
    def largura(self) -> int:
        return self._largura

    @property
    def usa_cor(self) -> bool:
        return self._cor

    @property
    def eof(self) -> bool:
        """True quando a entrada já terminou (Ctrl-D ou fim do fluxo)."""
        return self._eof

    # ------------------------------------------------------------ saida

    def escrever(self, linha: str = "") -> None:
        self._escrever(linha)

    def linhas(self, linhas: Iterable[str]) -> None:
        for linha in linhas:
            self._escrever(linha)

    def branco(self, n: int = 1) -> None:
        for _ in range(n):
            self._escrever("")

    def colorir(self, estilo: str, linha: str) -> str:
        """Aplica um estilo nomeado a uma linha, se a cor estiver ligada."""
        if not self._cor:
            return linha
        codigo = CORES.get(estilo)
        return f"{codigo}{linha}{_RESET}" if codigo else linha

    def titulo(self, linha: str) -> None:
        self._escrever(self.colorir("titulo", linha))

    def ok(self, linha: str) -> None:
        self._escrever(self.colorir("ok", linha))

    def aviso(self, linha: str) -> None:
        self._escrever(self.colorir("aviso", linha))

    def erro(self, linha: str) -> None:
        self._escrever(self.colorir("erro", linha))

    def sucesso(self, linha: str) -> None:
        self._escrever(self.colorir("sucesso", linha))

    def fraco(self, linha: str) -> None:
        self._escrever(self.colorir("fraco", linha))

    def destaque(self, linha: str) -> None:
        self._escrever(self.colorir("destaque", linha))

    # ------------------------------------------------------------ componentes

    def caixa(self, titulo: str, linhas: Sequence[str] = ()) -> None:
        self.linhas(texto.caixa(titulo, linhas, largura=self._largura))

    def tabela(
        self,
        cabecalho: Sequence[str],
        linhas: Sequence[Sequence[str]],
        *,
        alinhamentos: Sequence[str] | None = None,
        recuo: int = 0,
    ) -> None:
        self.linhas(
            texto.tabela(
                cabecalho,
                linhas,
                largura=self._largura,
                alinhamentos=alinhamentos,
                recuo=recuo,
            )
        )

    def regua(self) -> None:
        self.fraco(texto.regua(self._largura))

    def paragrafo(self, conteudo: str, recuo: int = 0) -> None:
        self.linhas(texto.paragrafo(conteudo, self._largura, recuo))

    # ------------------------------------------------------------ entrada

    def ler(self, prompt: str = "> ") -> str:
        """Lê uma linha. Devolve string vazia se a entrada terminar (Ctrl-D)."""
        try:
            return self._ler(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            self._eof = True
            return ""

    def confirmar(self, pergunta: str = "Confirma? (s/n) ") -> bool:
        resposta = self.ler(pergunta).lower()
        return resposta in ("s", "sim", "y", "yes")


class ConsoleMudo:
    """Console que descarta a saida e devolve entradas roteirizadas.

    Usado nos testes: alimenta uma lista de respostas e guarda o que teria sido
    escrito, para que a tela possa ser verificada.
    """

    __slots__ = ("escrito", "_respostas", "_indice", "largura", "_eof")

    def __init__(self, respostas: Iterable[str] = (), *, largura: int = texto.LARGURA_PADRAO) -> None:
        self.escrito: list[str] = []
        self._respostas = list(respostas)
        self._indice = 0
        self.largura = largura
        self._eof = False

    def _ler(self, prompt: str = "") -> str:
        if self._indice >= len(self._respostas):
            raise EOFError("entrada esgotada")
        valor = self._respostas[self._indice]
        self._indice += 1
        return valor

    # mesma interface do Console
    @property
    def usa_cor(self) -> bool:
        return False

    @property
    def eof(self) -> bool:
        return self._eof

    def escrever(self, linha: str = "") -> None:
        self.escrito.append(linha)

    def linhas(self, linhas: Iterable[str]) -> None:
        self.escrito.extend(linhas)

    def branco(self, n: int = 1) -> None:
        self.escrito.extend([""] * n)

    def colorir(self, estilo: str, linha: str) -> str:
        return linha

    def titulo(self, linha: str) -> None:
        self.escrever(linha)

    def ok(self, linha: str) -> None:
        self.escrever(linha)

    def aviso(self, linha: str) -> None:
        self.escrever(linha)

    def erro(self, linha: str) -> None:
        self.escrever(linha)

    def sucesso(self, linha: str) -> None:
        self.escrever(linha)

    def fraco(self, linha: str) -> None:
        self.escrever(linha)

    def destaque(self, linha: str) -> None:
        self.escrever(linha)

    def caixa(self, titulo: str, linhas: Sequence[str] = ()) -> None:
        self.linhas(texto.caixa(titulo, linhas, largura=self.largura))

    def tabela(self, cabecalho, linhas, *, alinhamentos=None, recuo=0) -> None:
        self.linhas(
            texto.tabela(
                cabecalho, linhas, largura=self.largura,
                alinhamentos=alinhamentos, recuo=recuo,
            )
        )

    def regua(self) -> None:
        self.escrever(texto.regua(self.largura))

    def paragrafo(self, conteudo: str, recuo: int = 0) -> None:
        self.linhas(texto.paragrafo(conteudo, self.largura, recuo))

    def ler(self, prompt: str = "> ") -> str:
        try:
            return self._ler(prompt).strip()
        except (EOFError, KeyboardInterrupt):
            self._eof = True
            return ""

    def confirmar(self, pergunta: str = "") -> bool:
        return self.ler(pergunta).lower() in ("s", "sim", "y", "yes")

    # ------------------------------------------------------------ inspecao

    @property
    def saida(self) -> str:
        """Tudo o que foi escrito, como um único texto."""
        return "\n".join(self.escrito)

    def contem(self, trecho: str) -> bool:
        return trecho in self.saida
