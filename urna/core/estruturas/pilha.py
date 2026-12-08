"""Pilha LIFO com nos encadeados.

Implementação própria: o exercicio pede explicitamente que a estrutura não seja
substituida por uma pronta de biblioteca.

Usos no jogo: historico de jogadas da Fase 2 (desfazer), estados anteriores na
Fase 3 (desfazer movimento) e a fronteira da DFS iterativa na busca em grafo.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterator


@dataclass(slots=True)
class _No:
    valor: Any
    abaixo: "_No | None" = None


class Pilha:
    """Pilha LIFO. Todas as operações são O(1)."""

    __slots__ = ("_topo", "_n")

    def __init__(self, itens: Iterator[Any] | None = None) -> None:
        self._topo: _No | None = None
        self._n = 0
        if itens is not None:
            for item in itens:
                self.push(item)

    def __len__(self) -> int:
        return self._n

    def __bool__(self) -> bool:
        return self._n > 0

    def __repr__(self) -> str:
        return f"Pilha({self.para_lista()!r})"

    @property
    def tamanho(self) -> int:
        return self._n

    def esta_vazia(self) -> bool:
        return self._n == 0

    def empilhar(self, valor: Any) -> None:
        """Empilha um valor no topo."""
        self._topo = _No(valor, self._topo)
        self._n += 1

    # Alias em ingles, usado pelos algoritmos de busca.
    push = empilhar

    def desempilhar(self) -> Any:
        """Desempilha e devolve o topo. Devolve None se a pilha estiver vazia."""
        if self._topo is None:
            return None
        no = self._topo
        self._topo = no.abaixo
        self._n -= 1
        return no.valor

    pop = desempilhar

    def topo(self) -> Any:
        """Consulta o topo sem remover. Devolve None se a pilha estiver vazia."""
        return self._topo.valor if self._topo else None

    peek = topo

    def limpar(self) -> None:
        self._topo = None
        self._n = 0

    def para_lista(self) -> list[Any]:
        """Elementos do topo para a base."""
        saida: list[Any] = []
        no = self._topo
        while no is not None:
            saida.append(no.valor)
            no = no.abaixo
        return saida

    def __iter__(self) -> Iterator[Any]:
        """Itera do topo para a base."""
        no = self._topo
        while no is not None:
            yield no.valor
            no = no.abaixo
