"""Grafo do mapa de Verídia, representado por lista de adjacência.

**Por que lista de adjacência e não matriz?** O mapa do jogo e esparso: o número
de conexões e da mesma ordem do número de locais (|E| ~ |V|). A lista ocupa
O(V + E) contra O(V^2) da matriz, e listar os vizinhos de um local custa O(grau)
em vez de O(V). Verificar se uma conexão existe custa O(grau), o que e aceitável
porque o grau e pequeno. A escolha precisa ser justificada no relatório
(seção 7.2 do enunciado).

**Grafo não dirigido.** Os corredores entre locais podem ser percorridos nos dois
sentidos. As restrições do cenario ficam nas *portas* (vertices guardados), não
no sentido da aresta, o que mantem o grafo simples e as regras explicitas.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterator


@dataclass(frozen=True, slots=True)
class Aresta:
    """Conexão entre dois locais, com o custo (peso) de percorre-la."""

    origem: str
    destino: str
    peso: int = 1


class Grafo:
    """Grafo com lista de adjacência. Aceita os modos não dirigido e dirigido."""

    __slots__ = ("_adjacencia", "_meta", "_arestas", "dirigido")

    def __init__(self, *, dirigido: bool = False) -> None:
        self.dirigido = dirigido
        self._adjacencia: dict[str, list[Aresta]] = {}
        self._meta: dict[str, dict] = {}
        self._arestas = 0

    # ------------------------------------------------------------ consulta

    def __len__(self) -> int:
        return len(self._adjacencia)

    def __contains__(self, vertice: str) -> bool:
        return vertice in self._adjacencia

    def __iter__(self) -> Iterator[str]:
        return iter(self._adjacencia)

    def __repr__(self) -> str:
        return (
            f"Grafo(V={self.num_vertices}, A={self.num_arestas}, "
            f"dirigido={self.dirigido})"
        )

    @property
    def num_vertices(self) -> int:
        return len(self._adjacencia)

    @property
    def num_arestas(self) -> int:
        return self._arestas

    def tem_vertice(self, vertice: str) -> bool:
        return vertice in self._adjacencia

    def meta(self, vertice: str) -> dict:
        """Dados associados ao vertice (nome, pista, coordenadas)."""
        return self._meta.get(vertice, {})

    def vizinhos(self, vertice: str) -> list[Aresta]:
        """Arestas que saem do vertice, na ordem em que foram inseridas.

        A ordem de inserção e preservada de proposito: e o que torna a ordem de
        visita da BFS e da DFS deterministica, e portanto testável.
        """
        return list(self._adjacencia.get(vertice, ()))

    def vizinhos_de(self, vertice: str) -> list[str]:
        """Apenas os identificadores dos vizinhos."""
        return [aresta.destino for aresta in self._adjacencia.get(vertice, ())]

    def grau(self, vertice: str) -> int:
        return len(self._adjacencia.get(vertice, ()))

    def vertices(self) -> list[str]:
        return list(self._adjacencia)

    def arestas(self) -> list[Aresta]:
        """Lista de arestas únicas. No modo não dirigido, cada par aparece uma vez."""
        saida: list[Aresta] = []
        vistos: set[tuple[str, str]] = set()
        for origem, vizinhos in self._adjacencia.items():
            for aresta in vizinhos:
                par: tuple[str, str] = (origem, aresta.destino)
                if not self.dirigido:
                    a, b = par
                    par = (a, b) if a <= b else (b, a)
                if par in vistos:
                    continue
                vistos.add(par)
                saida.append(Aresta(origem, aresta.destino, aresta.peso))
        return saida

    def peso(self, origem: str, destino: str) -> int | None:
        """Peso da aresta origem->destino, ou None se não existir."""
        for aresta in self._adjacencia.get(origem, ()):
            if aresta.destino == destino:
                return aresta.peso
        return None

    # ------------------------------------------------------------ construcao

    def adicionar_vertice(self, vertice: str, meta: dict | None = None) -> bool:
        """Cria o vertice. Devolve False se ele já existir."""
        if vertice in self._adjacencia:
            return False
        self._adjacencia[vertice] = []
        self._meta[vertice] = dict(meta or {})
        return True

    def adicionar_aresta(self, origem: str, destino: str, peso: int = 1) -> bool:
        """Cria uma conexão. Devolve False se algum vertice não existir ou se ela repetir."""
        if origem not in self._adjacencia or destino not in self._adjacencia:
            return False
        if any(aresta.destino == destino for aresta in self._adjacencia[origem]):
            return False
        if peso < 0:
            raise ValueError("o peso de uma aresta não pode ser negativo")
        self._adjacencia[origem].append(Aresta(origem, destino, peso))
        if not self.dirigido and origem != destino:
            self._adjacencia[destino].append(Aresta(destino, origem, peso))
        self._arestas += 1
        return True

    # ------------------------------------------------------------ analise

    def bifurcacoes(self, minimo: int = 3) -> list[str]:
        """Vertices com pelo menos `mínimo` saidas. A seção 7.1 exige ao menos uma."""
        return [v for v in self._adjacencia if self.grau(v) >= minimo]

    def isolados(self) -> list[str]:
        """Vertices sem nenhuma conexão."""
        return [v for v in self._adjacencia if self.grau(v) == 0]

    def alcancaveis(self, origem: str) -> set[str]:
        """Vertices alcançáveis a partir de `origem`, ignorando as regras do cenario."""
        if origem not in self._adjacencia:
            return set()
        vistos = {origem}
        pilha = [origem]
        while pilha:
            atual = pilha.pop()
            for destino in self.vizinhos_de(atual):
                if destino not in vistos:
                    vistos.add(destino)
                    pilha.append(destino)
        return vistos
