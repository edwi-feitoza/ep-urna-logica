"""Lista duplamente ligada.

Escolha da lista DUPLA, e não simples, por um motivo concreto do jogo: a lista
de custódia da Fase 2 cresce pelo fim e o "desfazer" remove o último elemento.
Com ponteiro para o anterior, `remover_fim` custa O(1); numa lista simples
seria preciso percorrer até o penultimo no, custando O(n). O preco e um
ponteiro extra por no, irrelevante para listas pequenas.

Usos no jogo: trilha de custódia (Fase 2) e o historico de ações da partida.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Iterator


@dataclass(slots=True)
class _No:
    valor: Any
    anterior: "_No | None" = None
    proximo: "_No | None" = None


class ListaLigada:
    """Lista duplamente ligada com ponteiros para o inicio e para o fim."""

    __slots__ = ("_inicio", "_fim", "_n")

    def __init__(self, itens: Iterator[Any] | None = None) -> None:
        self._inicio: _No | None = None
        self._fim: _No | None = None
        self._n = 0
        if itens is not None:
            for item in itens:
                self.inserir_fim(item)

    def __len__(self) -> int:
        return self._n

    def __bool__(self) -> bool:
        return self._n > 0

    def __iter__(self) -> Iterator[Any]:
        no = self._inicio
        while no is not None:
            yield no.valor
            no = no.proximo

    def __repr__(self) -> str:
        return f"ListaLigada({self.para_lista()!r})"

    @property
    def tamanho(self) -> int:
        return self._n

    def esta_vazia(self) -> bool:
        return self._n == 0

    # ------------------------------------------------------------ consulta

    def inicio(self) -> Any:
        """Primeiro elemento, ou None se a lista estiver vazia."""
        return self._inicio.valor if self._inicio else None

    def fim(self) -> Any:
        """Último elemento, ou None se a lista estiver vazia."""
        return self._fim.valor if self._fim else None

    def obter(self, indice: int) -> Any:
        """Elemento na posição `índice`. Custa O(min(i, n-i)) pela extremidade mais próxima."""
        if not -self._n <= indice < self._n:
            raise IndexError(f"índice {indice} fora do intervalo (tamanho {self._n})")
        if indice < 0:
            indice += self._n
        if indice < self._n // 2:
            no = self._inicio
            for _ in range(indice):
                no = no.proximo
            return no.valor
        no = self._fim
        for _ in range(self._n - 1 - indice):
            no = no.anterior
        return no.valor

    def buscar(self, predicado: Callable[[Any], bool]) -> int | None:
        """Devolve o índice do primeiro elemento que satisfaz `predicado`, ou None."""
        for i, valor in enumerate(self):
            if predicado(valor):
                return i
        return None

    def para_lista(self) -> list[Any]:
        return list(self)

    def percorrer(self, acao: Callable[[Any], None]) -> None:
        """Aplica `ação` a cada elemento, do inicio ao fim."""
        for valor in self:
            acao(valor)

    # ------------------------------------------------------------ insercao

    def inserir_inicio(self, valor: Any) -> None:
        no = _No(valor, None, self._inicio)
        if self._inicio is not None:
            self._inicio.anterior = no
        else:
            self._fim = no
        self._inicio = no
        self._n += 1

    def inserir_fim(self, valor: Any) -> None:
        no = _No(valor, self._fim, None)
        if self._fim is not None:
            self._fim.proximo = no
        else:
            self._inicio = no
        self._fim = no
        self._n += 1

    def inserir_em(self, indice: int, valor: Any) -> None:
        """Insere antes da posição `índice`. `índice == tamanho` insere no fim."""
        if indice < 0:
            indice += self._n
        if not 0 <= indice <= self._n:
            raise IndexError(f"índice {indice} fora do intervalo (tamanho {self._n})")
        if indice == 0:
            self.inserir_inicio(valor)
            return
        if indice == self._n:
            self.inserir_fim(valor)
            return
        alvo = self._no_em(indice)
        no = _No(valor, alvo.anterior, alvo)
        alvo.anterior.proximo = no
        alvo.anterior = no
        self._n += 1

    def _no_em(self, indice: int) -> _No:
        if indice < self._n // 2:
            no = self._inicio
            for _ in range(indice):
                no = no.proximo
        else:
            no = self._fim
            for _ in range(self._n - 1 - indice):
                no = no.anterior
        return no

    # ------------------------------------------------------------ remocao

    def remover_inicio(self) -> Any:
        if self._inicio is None:
            return None
        no = self._inicio
        self._inicio = no.proximo
        if self._inicio is not None:
            self._inicio.anterior = None
        else:
            self._fim = None
        self._n -= 1
        return no.valor

    def remover_fim(self) -> Any:
        if self._fim is None:
            return None
        no = self._fim
        self._fim = no.anterior
        if self._fim is not None:
            self._fim.proximo = None
        else:
            self._inicio = None
        self._n -= 1
        return no.valor

    def remover_em(self, indice: int) -> Any:
        if not -self._n <= indice < self._n:
            raise IndexError(f"índice {indice} fora do intervalo (tamanho {self._n})")
        if indice < 0:
            indice += self._n
        if indice == 0:
            return self.remover_inicio()
        if indice == self._n - 1:
            return self.remover_fim()
        no = self._no_em(indice)
        no.anterior.proximo = no.proximo
        no.proximo.anterior = no.anterior
        self._n -= 1
        return no.valor

    def remover(self, predicado: Callable[[Any], bool]) -> Any:
        """Remove o primeiro elemento que satisfaz `predicado`. Devolve None se não houver."""
        indice = self.buscar(predicado)
        return None if indice is None else self.remover_em(indice)

    def limpar(self) -> None:
        self._inicio = None
        self._fim = None
        self._n = 0
