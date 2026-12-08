"""Bubble Sort, Merge Sort e Quick Sort, implementados do zero.

Os três algoritmos recebem um comparador de três vias (`comparar(a, b)` devolve
negativo, zero ou positivo) e devolvem um `ResultadoOrdenação` com o vetor
ordenado, o número de comparações, o número de movimentações e o tempo.

Definições adotadas, que precisam constar do relatório:

  - **comparação**: cada chamada ao comparador;
  - **movimentação**: cada escrita de um elemento em uma posição do vetor.
    Uma troca conta 2 (duas escritas); no Merge Sort, cada cópia para o vetor
    auxiliar e cada cópia de volta conta 1.

Todas as funções ordenam uma CÓPIA e não alteram a entrada.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any, Callable, Sequence

Comparador = Callable[[Any, Any], int]


@dataclass(slots=True)
class _Contadores:
    comparacoes: int = 0
    movimentacoes: int = 0


@dataclass(frozen=True, slots=True)
class ResultadoOrdenacao:
    """Saida de uma execução de ordenação, com as métricas da seção 15.1."""

    vetor: list[Any]
    comparacoes: int
    movimentacoes: int
    tempo_ms: float
    algoritmo: str

    @property
    def tamanho(self) -> int:
        return len(self.vetor)


def _agora_ms() -> float:
    return time.perf_counter() * 1000.0


def _trocar(vetor: list, i: int, j: int, contadores: _Contadores) -> None:
    vetor[i], vetor[j] = vetor[j], vetor[i]
    contadores.movimentacoes += 2


def bubble_sort(itens: Sequence[Any], comparar: Comparador) -> ResultadoOrdenacao:
    """Bubble Sort com parada antecipada.

    Estável. O(n^2) no pior caso e no caso medio; O(n) quando já esta ordenado,
    gracas a bandeira `trocou`.
    """
    inicio = _agora_ms()
    vetor = list(itens)
    contadores = _Contadores()

    for i in range(len(vetor) - 1):
        trocou = False
        for j in range(len(vetor) - 1 - i):
            contadores.comparacoes += 1
            if comparar(vetor[j], vetor[j + 1]) > 0:
                _trocar(vetor, j, j + 1, contadores)
                trocou = True
        if not trocou:
            break

    return ResultadoOrdenacao(
        vetor=vetor,
        comparacoes=contadores.comparacoes,
        movimentacoes=contadores.movimentacoes,
        tempo_ms=_agora_ms() - inicio,
        algoritmo="bubble",
    )


def merge_sort(itens: Sequence[Any], comparar: Comparador) -> ResultadoOrdenacao:
    """Merge Sort top-down recursivo.

    Estável. O(n log n) em todos os casos e O(n) de memória auxiliar.
    Caso-base da recursao: trecho com zero ou um elemento.
    """
    inicio = _agora_ms()
    vetor = list(itens)
    auxiliar: list[Any] = [None] * len(vetor)
    contadores = _Contadores()

    def ordenar(lo: int, hi: int) -> None:
        if hi - lo < 1:
            return
        meio = (lo + hi) // 2
        ordenar(lo, meio)
        ordenar(meio + 1, hi)
        intercalar(lo, meio, hi)

    def intercalar(lo: int, meio: int, hi: int) -> None:
        i, j, k = lo, meio + 1, lo
        while i <= meio and j <= hi:
            contadores.comparacoes += 1
            # `<= 0` preserva a ordem original dos empates: e o que torna o
            # algoritmo estavel.
            if comparar(vetor[i], vetor[j]) <= 0:
                auxiliar[k] = vetor[i]
                i += 1
            else:
                auxiliar[k] = vetor[j]
                j += 1
            contadores.movimentacoes += 1
            k += 1
        while i <= meio:
            auxiliar[k] = vetor[i]
            i += 1
            k += 1
            contadores.movimentacoes += 1
        while j <= hi:
            auxiliar[k] = vetor[j]
            j += 1
            k += 1
            contadores.movimentacoes += 1
        for k in range(lo, hi + 1):
            vetor[k] = auxiliar[k]
            contadores.movimentacoes += 1

    ordenar(0, len(vetor) - 1)

    return ResultadoOrdenacao(
        vetor=vetor,
        comparacoes=contadores.comparacoes,
        movimentacoes=contadores.movimentacoes,
        tempo_ms=_agora_ms() - inicio,
        algoritmo="merge",
    )


def quick_sort(itens: Sequence[Any], comparar: Comparador) -> ResultadoOrdenacao:
    """Quick Sort com partição de Lomuto e pivo no elemento do meio.

    NÃO e estável. Caso medio O(n log n); pior caso O(n^2), quando a partição
    fica muito desequilibrada.

    A recursao e feita na MENOR partição e a iteração continua na maior, o que
    limita a profundidade da pilha de chamadas a O(log n) e evita estourar o
    limite de recursao do Python em entradas desfavoráveis.
    """
    inicio = _agora_ms()
    vetor = list(itens)
    contadores = _Contadores()

    def ordenar(lo: int, hi: int) -> None:
        while lo < hi:
            meio = (lo + hi) // 2
            if meio != hi:
                _trocar(vetor, meio, hi, contadores)

            pivo = vetor[hi]
            i = lo
            for j in range(lo, hi):
                contadores.comparacoes += 1
                if comparar(vetor[j], pivo) < 0:
                    if i != j:
                        _trocar(vetor, i, j, contadores)
                    i += 1
            if i != hi:
                _trocar(vetor, i, hi, contadores)

            # Apos a particao, `i` esta na posicao definitiva.
            if i - lo < hi - i:
                ordenar(lo, i - 1)
                lo = i + 1
            else:
                ordenar(i + 1, hi)
                hi = i - 1

    ordenar(0, len(vetor) - 1)

    return ResultadoOrdenacao(
        vetor=vetor,
        comparacoes=contadores.comparacoes,
        movimentacoes=contadores.movimentacoes,
        tempo_ms=_agora_ms() - inicio,
        algoritmo="quick",
    )


@dataclass(frozen=True, slots=True)
class Algoritmo:
    id: str
    nome: str
    funcao: Callable[[Sequence[Any], Comparador], ResultadoOrdenacao]
    complexidade: str


ALGORITMOS: dict[str, Algoritmo] = {
    "bubble": Algoritmo("bubble", "Bubble Sort", bubble_sort, "O(n^2)"),
    "merge": Algoritmo("merge", "Merge Sort", merge_sort, "O(n log n)"),
    "quick": Algoritmo("quick", "Quick Sort", quick_sort, "O(n log n) médio; O(n^2) pior"),
}


def ordenar(id_algoritmo: str, itens: Sequence[Any], comparar: Comparador) -> ResultadoOrdenacao:
    """Executa o algoritmo escolhido pelo identificador."""
    try:
        algoritmo = ALGORITMOS[id_algoritmo]
    except KeyError:
        disponiveis = ", ".join(ALGORITMOS)
        raise ValueError(
            f"algoritmo desconhecido: {id_algoritmo!r} (disponíveis: {disponiveis})"
        ) from None
    return algoritmo.funcao(itens, comparar)
