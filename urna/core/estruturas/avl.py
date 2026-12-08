"""Árvore AVL: árvore binaria de busca auto-balanceada.

Usada no jogo para indexar os estados já visitados (Fase 4 e o controle de
repetição do solver). A chave de cada no e a chave canônica do estado.

Invariante: para todo no, |altura(esq) - altura(dir)| <= 1. Com essa invariante
a altura fica limitada a aproximadamente 1,44 * log2(n + 2), e busca e inserção
custam O(log n) em vez do O(n) de uma árvore binaria de busca sem balanceamento.

As rotações são registradas em `eventos`, e os contadores por tipo ficam em
`rotações`, para que a Fase 4 e o relatório possam exibi-los.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Callable, Iterator


@dataclass(slots=True)
class No:
    """No da árvore. `altura` e a altura do no (folha = 1)."""

    chave: Any
    valor: Any = True
    esquerda: "No | None" = None
    direita: "No | None" = None
    altura: int = 1

    @property
    def fator_balanceamento(self) -> int:
        return _altura(self.esquerda) - _altura(self.direita)


def _altura(no: "No | None") -> int:
    return no.altura if no is not None else 0


def _atualizar_altura(no: No) -> None:
    no.altura = 1 + max(_altura(no.esquerda), _altura(no.direita))


@dataclass(slots=True)
class ResultadoInsercao:
    inserido: bool
    rotacoes: int

    def __bool__(self) -> bool:
        return self.inserido


@dataclass(slots=True)
class ResultadoBusca:
    encontrado: bool
    valor: Any = None
    caminho: list[Any] = field(default_factory=list)

    @property
    def comparacoes(self) -> int:
        return len(self.caminho)


def _comparador_padrao(a: Any, b: Any) -> int:
    return (a > b) - (a < b)


class AVL:
    """Árvore AVL com inserção que rejeita chaves repetidas."""

    __slots__ = ("_raiz", "_n", "_comparar", "rotacoes", "eventos", "duplicadas")

    def __init__(self, comparar: Callable[[Any, Any], int] | None = None) -> None:
        self._raiz: No | None = None
        self._n = 0
        self._comparar = comparar or _comparador_padrao
        self.rotacoes: dict[str, int] = {"LL": 0, "RR": 0, "LR": 0, "RL": 0}
        self.eventos: list[dict] = []
        self.duplicadas = 0

    def __len__(self) -> int:
        return self._n

    def __bool__(self) -> bool:
        return self._n > 0

    def __contains__(self, chave: Any) -> bool:
        return self.buscar(chave).encontrado

    def __iter__(self) -> Iterator[Any]:
        return iter(self.em_ordem())

    def __repr__(self) -> str:
        return f"AVL(n={self._n}, altura={self.altura}, rotações={self.total_rotacoes})"

    # ------------------------------------------------------------ estado

    @property
    def tamanho(self) -> int:
        return self._n

    @property
    def raiz(self) -> No | None:
        return self._raiz

    @property
    def altura(self) -> int:
        return _altura(self._raiz)

    @property
    def total_rotacoes(self) -> int:
        return sum(self.rotacoes.values())

    # ------------------------------------------------------------ operacoes

    def _registrar_rotacao(self, tipo: str, chave: Any) -> None:
        self.rotacoes[tipo] += 1
        self.eventos.append({"tipo": tipo, "no_desbalanceado": chave})

    def _rotacionar_direita(self, y: No) -> No:
        """Rotação simples à direita (caso LL: desbalanceado para à esquerda)."""
        x = y.esquerda
        y.esquerda = x.direita
        x.direita = y
        _atualizar_altura(y)
        _atualizar_altura(x)
        return x

    def _rotacionar_esquerda(self, x: No) -> No:
        """Rotação simples à esquerda (caso RR: desbalanceado para à direita)."""
        y = x.direita
        x.direita = y.esquerda
        y.esquerda = x
        _atualizar_altura(x)
        _atualizar_altura(y)
        return y

    def _rebalancear(self, no: No) -> No:
        _atualizar_altura(no)
        fb = no.fator_balanceamento

        if fb > 1:  # pesado a esquerda
            if no.esquerda.fator_balanceamento < 0:
                # caso LR: filho esquerdo pesado a direita
                no.esquerda = self._rotacionar_esquerda(no.esquerda)
                self._registrar_rotacao("LR", no.chave)
            else:
                self._registrar_rotacao("LL", no.chave)
            return self._rotacionar_direita(no)

        if fb < -1:  # pesado a direita
            if no.direita.fator_balanceamento > 0:
                # caso RL: filho direito pesado a esquerda
                no.direita = self._rotacionar_direita(no.direita)
                self._registrar_rotacao("RL", no.chave)
            else:
                self._registrar_rotacao("RR", no.chave)
            return self._rotacionar_esquerda(no)

        return no

    def inserir(self, chave: Any, valor: Any = True) -> ResultadoInsercao:
        """Insere `chave`. Chave repetida e rejeitada sem alterar a árvore."""
        rotacoes_antes = self.total_rotacoes
        inserido = False

        def inserir_em(no: No | None) -> No:
            nonlocal inserido
            if no is None:
                inserido = True
                return No(chave, valor)
            ordem = self._comparar(chave, no.chave)
            if ordem < 0:
                no.esquerda = inserir_em(no.esquerda)
            elif ordem > 0:
                no.direita = inserir_em(no.direita)
            else:
                return no  # chave ja existe
            return self._rebalancear(no)

        self._raiz = inserir_em(self._raiz)
        if inserido:
            self._n += 1
        else:
            self.duplicadas += 1
        return ResultadoInsercao(inserido, self.total_rotacoes - rotacoes_antes)

    def buscar(self, chave: Any) -> ResultadoBusca:
        """Busca iterativa. Registra o caminho percorrido da raiz até o no."""
        caminho: list[Any] = []
        no = self._raiz
        while no is not None:
            caminho.append(no.chave)
            ordem = self._comparar(chave, no.chave)
            if ordem == 0:
                return ResultadoBusca(True, no.valor, caminho)
            no = no.esquerda if ordem < 0 else no.direita
        return ResultadoBusca(False, None, caminho)

    def contem(self, chave: Any) -> bool:
        return self.buscar(chave).encontrado

    def minimo(self) -> Any:
        """Menor chave da árvore, ou None se estiver vazia."""
        if self._raiz is None:
            return None
        no = self._raiz
        while no.esquerda is not None:
            no = no.esquerda
        return no.chave

    def maximo(self) -> Any:
        """Maior chave da árvore, ou None se estiver vazia."""
        if self._raiz is None:
            return None
        no = self._raiz
        while no.direita is not None:
            no = no.direita
        return no.chave

    def em_ordem(self) -> list[Any]:
        """Chaves em ordem crescente (percurso em ordem)."""
        saida: list[Any] = []

        def percorrer(no: No | None) -> None:
            if no is None:
                return
            percorrer(no.esquerda)
            saida.append(no.chave)
            percorrer(no.direita)

        percorrer(self._raiz)
        return saida

    # ------------------------------------------------------------ inspecao

    def para_dicionario(self) -> dict | None:
        """Estrutura simples para desenhar: {chave, altura, fb, esquerda, direita}."""

        def converter(no: No | None) -> dict | None:
            if no is None:
                return None
            return {
                "chave": no.chave,
                "altura": no.altura,
                "fb": no.fator_balanceamento,
                "esquerda": converter(no.esquerda),
                "direita": converter(no.direita),
            }

        return converter(self._raiz)

    def para_texto(self) -> str:
        """Desenho em texto, girado 90 graus: a subarvore direita aparece no topo.

        Cada linha mostra `chave (h=altura, fb=fator)`, como a seção 8.1 do
        enunciado pede para exibir durante os testes.
        """
        linhas: list[str] = []

        def desenhar(no: No | None, prefixo: str, lado: str) -> None:
            if no is None:
                return
            desenhar(no.direita, prefixo + ("|   " if lado == "esq" else "    "), "dir")
            if lado == "raiz":
                marca = ""
            elif lado == "dir":
                marca = "+-- "
            else:
                marca = "\\-- "
            linhas.append(f"{prefixo}{marca}{no.chave} (h={no.altura}, fb={no.fator_balanceamento})")
            desenhar(no.esquerda, prefixo + ("|   " if lado == "dir" else "    "), "esq")

        desenhar(self._raiz, "", "raiz")
        return "\n".join(linhas) if linhas else "(árvore vazia)"

    def verificar_invariantes(self) -> bool:
        """Confere ordem de busca, balanceamento e alturas. Levanta erro se violar."""

        def verificar(no: No | None, minimo: Any, maximo: Any) -> int:
            if no is None:
                return 0
            if minimo is not None and self._comparar(no.chave, minimo) <= 0:
                raise AssertionError(f"violação da ordem de busca em {no.chave!r}")
            if maximo is not None and self._comparar(no.chave, maximo) >= 0:
                raise AssertionError(f"violação da ordem de busca em {no.chave!r}")
            altura_esq = verificar(no.esquerda, minimo, no.chave)
            altura_dir = verificar(no.direita, no.chave, maximo)
            if abs(altura_esq - altura_dir) > 1:
                raise AssertionError(f"no {no.chave!r} desbalanceado")
            if no.altura != 1 + max(altura_esq, altura_dir):
                raise AssertionError(f"altura incorreta em {no.chave!r}")
            return no.altura

        verificar(self._raiz, None, None)
        return True
