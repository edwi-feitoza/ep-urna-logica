"""Motor de busca no espaço de estados: BFS, DFS iterativa e DFS recursiva.

O motor e generico de proposito. Ele não sabe o que e um mapa, uma pista ou uma
evidência: recebe um `Problema`, que e apenas

    estado inicial, função de chave, teste de objetivo, gerador de sucessores.

Com essa forma o mesmo motor resolve o mapa da Fase 3 e, mais adiante, a
custódia da Fase 2. E como os sucessores são gerados pelas mesmas funções que
validam a jogada manual, o solver não consegue aceitar um caminho que o jogador
não poderia percorrer (seção 13, etapa 11 do enunciado).

**Estados visitados ficam numa AVL** indexada pela chave canônica. Consultar e
inserir custam O(log n), e um estado repetido não é expandido de novo. Sem esse
controle a busca em largura poderia reexpandir o mesmo estado indefinidamente,
porque voltar a um local anterior e sempre possível no grafo.

Estrategias:

  - `bfs`: largura, com fila própria. Visita por camadas. Como toda aresta custa
    o mesmo, encontra o caminho com MENOR NÚMERO DE MOVIMENTOS. Com pesos
    diferentes isso deixaria de valer: ela minimizaria arestas, não custo.
  - `dfs`: profundidade iterativa, com pilha própria.
  - `dfs-rec`: profundidade recursiva, com caso-base e condição de retorno
    explicitados, como a seção 9.2 pede.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Any, Callable, Sequence

from .estruturas import AVL, Fila, Pilha

Chave = Callable[[Any], str]
Objetivo = Callable[[Any], bool]
Sucessores = Callable[[Any], Sequence[tuple[str, Any]]]


@dataclass(frozen=True, slots=True)
class Problema:
    """Descrição abstrata de um problema de busca."""

    inicial: Any
    chave: Chave
    objetivo: Objetivo
    sucessores: Sucessores


@dataclass(slots=True)
class NoArvore:
    """No da árvore de busca. `pai_id` e `None` na raiz."""

    id: int
    pai_id: int | None
    acao: str | None
    chave: str
    profundidade: int
    repetido: bool = False
    objetivo: bool = False

    def rotulo(self) -> str:
        """Texto curto para desenhar a árvore."""
        if self.pai_id is None:
            return "inicio"
        if self.acao is None:
            # No criado apenas para mostrar que o estado ja tinha sido visitado.
            return "(repetido)"
        return f"-> {self.acao}"

    def marcador(self) -> str:
        if self.objetivo:
            return "  [OBJETIVO]"
        if self.repetido:
            return "  [já visitado]"
        return ""


@dataclass(slots=True)
class Metricas:
    """Métricas da seção 15.1, para a tela de resultado e o relatório."""

    estrategia: str = ""
    expandidos: int = 0
    gerados: int = 0
    repetidos_evitados: int = 0
    max_fronteira: int = 0
    profundidade_max: int = 0
    tempo_ms: float = 0.0
    altura_avl: int = 0
    tamanho_avl: int = 0
    rotacoes_avl: int = 0
    comprimento_caminho: int = 0
    custo: int = 0

    def resumo(self) -> str:
        """Linha única legível, usada nas telas de texto."""
        return (
            f"expandidos={self.expandidos} gerados={self.gerados} "
            f"repetidos={self.repetidos_evitados} fronteira_max={self.max_fronteira} "
            f"profundidade={self.profundidade_max} altura_avl={self.altura_avl} "
            f"caminho={self.comprimento_caminho} custo={self.custo} "
            f"tempo={self.tempo_ms:.3f}ms"
        )


@dataclass(slots=True)
class Resultado:
    """Saida de uma busca."""

    encontrado: bool
    truncado: bool
    caminho: list[tuple[str, Any]] = field(default_factory=list)
    ordem_visita: list[str] = field(default_factory=list)
    arvore: list[NoArvore] = field(default_factory=list)
    metricas: Metricas = field(default_factory=Metricas)
    visitados: AVL | None = None

    @property
    def acoes(self) -> list[str]:
        """Apenas as ações do caminho, sem os estados intermediarios."""
        return [acao for acao, _ in self.caminho]

    @property
    def nos(self) -> list[str]:
        """Vertices visitados na ordem de visita da busca."""
        return [chave.split("|", 1)[0] for chave in self.ordem_visita]


ESTRATEGIAS: dict[str, str] = {
    "bfs": "BFS (largura, fila)",
    "dfs": "DFS iterativa (pilha)",
    "dfs-rec": "DFS recursiva",
}


def _agora_ms() -> float:
    return time.perf_counter() * 1000.0


def buscar(
    problema: Problema,
    *,
    estrategia: str = "bfs",
    max_estados: int = 200_000,
    registrar_arvore: bool = True,
) -> Resultado:
    """Executa a busca e devolve caminho, ordem de visita, árvore e métricas.

    `max_estados` limita a expansao. Quando o limite e atingido o resultado vem
    com `truncado=True`, em vez de rodar indefinidamente: a seção 8.3 do
    enunciado pede que a aplicação rode em tempo razoável e declare suas
    limitações.
    """
    if estrategia not in ESTRATEGIAS:
        disponiveis = ", ".join(ESTRATEGIAS)
        raise ValueError(f"estrategia desconhecida: {estrategia!r} (disponíveis: {disponiveis})")
    if max_estados < 1:
        raise ValueError("max_estados precisa ser >= 1")

    inicio_relogio = _agora_ms()
    visitados = AVL()
    arvore: list[NoArvore] = []
    ordem_visita: list[str] = []
    metricas = Metricas(estrategia=estrategia)
    truncado = False

    def criar_no(
        estado: Any,
        pai: "_No | None",
        acao: str | None,
        profundidade: int,
        *,
        repetido: bool = False,
    ) -> "_No":
        no = _No(estado, pai, acao, profundidade, len(arvore))
        if registrar_arvore:
            arvore.append(
                NoArvore(
                    id=no.id,
                    pai_id=pai.id if pai is not None else None,
                    acao=acao,
                    chave=problema.chave(estado),
                    profundidade=profundidade,
                    repetido=repetido,
                )
            )
        return no

    def registrar_visita(no: "_No") -> None:
        metricas.expandidos += 1
        metricas.profundidade_max = max(metricas.profundidade_max, no.profundidade)
        ordem_visita.append(problema.chave(no.estado))

    def marcar_objetivo(no: "_No") -> None:
        if registrar_arvore:
            arvore[no.id].objetivo = True

    def registrar_repetido(estado: Any, pai: "_No") -> None:
        metricas.repetidos_evitados += 1
        if registrar_arvore:
            criar_no(estado, pai, None, pai.profundidade + 1, repetido=True)

    final: "_No | None" = None

    if estrategia == "bfs":
        fila = Fila()
        raiz = criar_no(problema.inicial, None, None, 0)
        visitados.inserir(problema.chave(problema.inicial))
        fila.enfileirar(raiz)
        metricas.max_fronteira = 1

        while not fila.esta_vazia():
            if metricas.expandidos >= max_estados:
                truncado = True
                break
            no = fila.desenfileirar()
            registrar_visita(no)
            if problema.objetivo(no.estado):
                final = no
                marcar_objetivo(no)
                break
            for acao, sucessor in problema.sucessores(no.estado):
                chave = problema.chave(sucessor)
                if visitados.contem(chave):
                    registrar_repetido(sucessor, no)
                    continue
                # Marcado ao ENFILEIRAR: e o que impede que o mesmo estado
                # entre na fila duas vezes por caminhos diferentes e garante
                # que a primeira chegada e a de menor numero de movimentos.
                visitados.inserir(chave)
                metricas.gerados += 1
                fila.enfileirar(criar_no(sucessor, no, acao, no.profundidade + 1))
                metricas.max_fronteira = max(metricas.max_fronteira, fila.tamanho)

    elif estrategia == "dfs":
        pilha = Pilha()
        pilha.empilhar(_No(problema.inicial, None, None, 0, -1))
        metricas.max_fronteira = 1

        while not pilha.esta_vazia():
            if metricas.expandidos >= max_estados:
                truncado = True
                break
            item = pilha.desempilhar()
            chave = problema.chave(item.estado)
            # Marcado ao DESEMPILHAR: o mesmo estado pode ter sido empilhado
            # varias vezes, e so a primeira saida conta.
            if visitados.contem(chave):
                if item.pai is not None:
                    registrar_repetido(item.estado, item.pai)
                continue
            visitados.inserir(chave)
            no = criar_no(item.estado, item.pai, item.acao, item.profundidade)
            registrar_visita(no)
            if problema.objetivo(no.estado):
                final = no
                marcar_objetivo(no)
                break
            sucessores = problema.sucessores(no.estado)
            # Empilha ao contrario para que o primeiro sucessor saia primeiro.
            for acao, sucessor in reversed(list(sucessores)):
                metricas.gerados += 1
                pilha.empilhar(_No(sucessor, no, acao, no.profundidade + 1, -1))
            metricas.max_fronteira = max(metricas.max_fronteira, pilha.tamanho)

    else:  # dfs-rec
        # A profundidade da recursao e o tamanho da pilha de chamadas.
        def recursiva(
            estado: Any, pai: "_No | None", acao: str | None, profundidade: int
        ) -> "_No | None":
            nonlocal truncado
            if metricas.expandidos >= max_estados:
                truncado = True
                return None

            chave = problema.chave(estado)
            # CASO-BASE 1: estado ja visitado; nao ha o que explorar aqui.
            if visitados.contem(chave):
                if pai is not None:
                    registrar_repetido(estado, pai)
                return None

            visitados.inserir(chave)
            no = criar_no(estado, pai, acao, profundidade)
            registrar_visita(no)
            # Na recursao a fronteira e a pilha de chamadas: profundidade + 1.
            metricas.max_fronteira = max(metricas.max_fronteira, profundidade + 1)

            # CASO-BASE 2: o estado atual e o objetivo.
            if problema.objetivo(estado):
                marcar_objetivo(no)
                return no

            # CHAMADAS RECURSIVAS: um ramo por sucessor, em profundidade.
            for acao_sucessor, sucessor in problema.sucessores(estado):
                metricas.gerados += 1
                achado = recursiva(sucessor, no, acao_sucessor, profundidade + 1)
                if achado is not None:
                    return achado
                if truncado:
                    return None
            # CONDICAO DE RETORNO: sucessores esgotados sem achar o objetivo.
            return None

        metricas.max_fronteira = 1
        final = recursiva(problema.inicial, None, None, 0)

    caminho = _reconstruir_caminho(final)
    custo = _custo_do_caminho(problema, caminho)

    metricas.tempo_ms = _agora_ms() - inicio_relogio
    metricas.altura_avl = visitados.altura
    metricas.tamanho_avl = visitados.tamanho
    metricas.rotacoes_avl = visitados.total_rotacoes
    metricas.comprimento_caminho = len(caminho)
    metricas.custo = custo

    return Resultado(
        encontrado=final is not None,
        truncado=truncado,
        caminho=caminho,
        ordem_visita=ordem_visita,
        arvore=arvore,
        metricas=metricas,
        visitados=visitados,
    )


@dataclass(slots=True)
class _No:
    """No interno da busca, com referência direta ao pai para reconstruir o caminho."""

    estado: Any
    pai: "_No | None"
    acao: str | None
    profundidade: int
    id: int


def _reconstruir_caminho(final: _No | None) -> list[tuple[str, Any]]:
    caminho: list[tuple[str, Any]] = []
    no = final
    while no is not None and no.pai is not None:
        caminho.append((no.acao, no.estado))
        no = no.pai
    caminho.reverse()
    return caminho


def _custo_do_caminho(problema: Problema, caminho: list[tuple[str, Any]]) -> int:
    """Custo total, quando os estados souberem informar a energia consumida.

    O motor não conhece o significado dos estados, então tenta uma convenção
    simples: se o estado tiver atributo `energia` e o inicial também, o custo e a
    diferença. Caso contrario devolve apenas o número de movimentos.
    """
    if not caminho:
        return 0
    energia_inicial = getattr(problema.inicial, "energia", None)
    energia_final = getattr(caminho[-1][1], "energia", None)
    if isinstance(energia_inicial, int) and isinstance(energia_final, int):
        return energia_inicial - energia_final
    return len(caminho)


def arvore_para_texto(arvore: Sequence[NoArvore], limite: int = 200) -> str:
    """Desenha a árvore de busca em texto, recuada por profundidade."""
    if not arvore:
        return "(árvore de busca vazia)"

    filhos: dict[int, list[NoArvore]] = {}
    for no in arvore:
        if no.pai_id is None:
            continue
        filhos.setdefault(no.pai_id, []).append(no)

    linhas: list[str] = []
    cortado = False

    def desenhar(no: NoArvore, prefixo: str, ultimo: bool, raiz: bool) -> None:
        nonlocal cortado
        if len(linhas) >= limite:
            cortado = True
            return
        if raiz:
            marca = ""
        else:
            marca = "\\-- " if ultimo else "+-- "
        linhas.append(
            f"{prefixo}{marca}{no.rotulo()}  [{no.chave}]{no.marcador()}"
        )
        netos = filhos.get(no.id, [])
        for indice, neto in enumerate(netos):
            desenhar(
                neto,
                prefixo + ("" if raiz else ("    " if ultimo else "|   ")),
                indice == len(netos) - 1,
                False,
            )

    desenhar(arvore[0], "", True, True)
    if cortado:
        linhas.append(f"... (árvore truncada em {limite} linhas; nos: {len(arvore)})")
    return "\n".join(linhas)


def comparar_estrategias(
    problema: Problema,
    *,
    estrategias: Sequence[str] = ("bfs", "dfs", "dfs-rec"),
    max_estados: int = 200_000,
) -> dict[str, Resultado]:
    """Executa todas as estrategias sobre o mesmo problema.

    A seção 9.1 exige comparar BFS e DFS em pelo menos dois cenarios. Devolve os
    resultados no mesmo formato, para que a interface só precise tabular.
    """
    return {
        nome: buscar(
            problema,
            estrategia=nome,
            max_estados=max_estados,
            registrar_arvore=False,
        )
        for nome in estrategias
    }
