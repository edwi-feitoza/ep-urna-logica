"""Fila FIFO com nos encadeados.

Implementação própria, sem `list.pop(0)` nem `collections.deque`: o enunciado
pede estruturas implementadas pelo aluno.

Usos no jogo: fila de entrada da Central de Triagem (Fase 2) e a fronteira da
busca em largura (BFS) no grafo.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterator


@dataclass(slots=True)
class _No:
    valor: Any
    proximo: "_No | None" = None


class Fila:
    """Fila FIFO. Todas as operações são O(1)."""

    __slots__ = ("_inicio", "_fim", "_n")

    def __init__(self, itens: Iterator[Any] | None = None) -> None:
        self._inicio: _No | None = None
        self._fim: _No | None = None
        self._n = 0
        if itens is not None:
            for item in itens:
                self.enfileirar(item)

    def __len__(self) -> int:
        return self._n

    def __bool__(self) -> bool:
        return self._n > 0

    def __repr__(self) -> str:
        return f"Fila({self.para_lista()!r})"

    @property
    def tamanho(self) -> int:
        return self._n

    def esta_vazia(self) -> bool:
        return self._n == 0

    def enfileirar(self, valor: Any) -> None:
        """Insere no fim da fila."""
        no = _No(valor)
        if self._fim is not None:
            self._fim.proximo = no
        else:
            self._inicio = no
        self._fim = no
        self._n += 1

    enqueue = enfileirar

    def desenfileirar(self) -> Any:
        """Remove e devolve o primeiro. Devolve None se a fila estiver vazia."""
        if self._inicio is None:
            return None
        no = self._inicio
        self._inicio = no.proximo
        if self._inicio is None:
            self._fim = None
        self._n -= 1
        return no.valor

    dequeue = desenfileirar

    def primeiro(self) -> Any:
        """Consulta o primeiro sem remover. Devolve None se estiver vazia."""
        return self._inicio.valor if self._inicio else None

    front = primeiro

    def devolver_ao_inicio(self, valor: Any) -> None:
        """Reinsere um valor na frente da fila.

        Existe apenas para o mecanismo de desfazer (reverter um dequeue). O jogo
        nunca a usa como jogada normal: uma fila que cresce pela frente deixaria
        de ser FIFO na prática.
        """
        no = _No(valor, self._inicio)
        self._inicio = no
        if self._fim is None:
            self._fim = no
        self._n += 1

    def limpar(self) -> None:
        self._inicio = None
        self._fim = None
        self._n = 0

    def para_lista(self) -> list[Any]:
        """Elementos do primeiro (próximo a sair) ao último."""
        saida: list[Any] = []
        no = self._inicio
        while no is not None:
            saida.append(no.valor)
            no = no.proximo
        return saida

    def __iter__(self) -> Iterator[Any]:
        no = self._inicio
        while no is not None:
            yield no.valor
            no = no.proximo
