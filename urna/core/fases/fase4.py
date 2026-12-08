"""Fase 4 - O Cofre dos Estados.

Duas ideias, uma fase: **distinguir** estados equivalentes de distintos e
**operar** a árvore AVL que indexa o que já foi visitado.

Cinco tarefas verificáveis, todas necessárias para o selo:

  1. classificar três pares de estados (equivalentes ou distintos);
  2. inserir estados na AVL pela chave canônica;
  3. provocar ao menos uma rotação, com a árvore antes e depois;
  4. tentar inserir uma chave repetida e obter a recusa;
  5. buscar uma chave existente e uma inexistente.

O par central e o do enunciado (seção 8.2): mesma posição, com e sem a pista de
autenticação. As ações possíveis mudam, então os estados não podem receber a
mesma chave. Já a ordem de coleta das pistas não muda nada, e a chave canônica
ordena as listas para que esses dois casos coincidam.
"""

from __future__ import annotations

from ..cenario import Cenario, Estado
from ..plural import com_numero, plural
from ..estruturas import AVL
from ..feedback import Resposta

# ---------------------------------------------------------------- enigma


def _estado(posicao: str, pistas=(), portas=(), energia: int = 5) -> Estado:
    return Estado(posicao, tuple(pistas), tuple(portas), energia)


PARES: tuple[dict, ...] = (
    {
        "id": "p1",
        "titulo": "Mesma posição, com e sem a pista de autenticação",
        "a": _estado("D", ["AUTH"], ["P2"], 5),
        "b": _estado("D", [], [], 5),
        "equivalentes": False,
        "explicacao": (
            "Distintos. Com AUTH a porta P2 do Centro de Validação está liberada; "
            "sem AUTH ela continua bloqueada. As ações possíveis são diferentes."
        ),
    },
    {
        "id": "p2",
        "titulo": "Mesmas pistas coletadas em ordens diferentes",
        "a": _estado("E", ["AUTH", "SEQ"], ["P1", "P2"], 4),
        "b": _estado("E", ["SEQ", "AUTH"], ["P2", "P1"], 4),
        "equivalentes": True,
        "explicacao": (
            "Equivalentes. A ordem de coleta não muda o que é possível fazer: a "
            "chave canônica ordena pistas e portas, então as duas chaves coincidem."
        ),
    },
    {
        "id": "p3",
        "titulo": "Mesma posição e pistas, energia diferente",
        "a": _estado("C", [], [], 7),
        "b": _estado("C", [], [], 3),
        "equivalentes": False,
        "explicacao": (
            "Distintos. Com menos energia há menos movimentos possíveis, e o "
            "alcance até o destino muda. A energia faz parte da chave."
        ),
    },
)

# Sequencia curta que provoca rotacao simples a esquerda (caso RR) na terceira
# insercao: 8, 4, 9 nao desbalanceiam; a ordem abaixo desbalanceia de proposito.
SEQUENCIA_ROTACAO: tuple[tuple[str, tuple[str, ...], int], ...] = (
    ("A", (), 8),
    ("B", (), 7),
    ("C", (), 7),
)


class Fase4:
    """Operação da AVL e classificação de estados."""

    __slots__ = (
        "cenario",
        "avl",
        "respostas",
        "objetivos",
        "log",
        "eventos_de_rotacao",
        "_altura_antes",
        "_texto_antes",
    )

    def __init__(self, cenario: Cenario | None = None) -> None:
        self.cenario = cenario
        self.reiniciar()

    def reiniciar(self) -> None:
        self.avl: AVL = AVL()
        self.respostas: dict[str, bool | None] = {par["id"]: None for par in PARES}
        self.objetivos: dict[str, bool] = {
            "classificacao": False,
            "insercao": False,
            "rotacao": False,
            "duplicata": False,
            "busca_existente": False,
            "busca_inexistente": False,
        }
        self.log: list[str] = []
        self.eventos_de_rotacao: list[dict] = []
        self._altura_antes: int | None = None
        self._texto_antes: str = ""

    # ------------------------------------------------------------ tarefa 1

    def pares(self) -> list[dict]:
        """Os pares do enigma, sem revelar a resposta."""
        return [
            {
                "id": par["id"],
                "titulo": par["titulo"],
                "chave_a": par["a"].chave,
                "chave_b": par["b"].chave,
                "respondido": self.respostas[par["id"]],
            }
            for par in PARES
        ]

    def classificar(self, par_id: str, equivalentes: bool) -> Resposta:
        """Joga a classificação de um par."""
        par = next((p for p in PARES if p["id"] == par_id), None)
        if par is None:
            return Resposta.recusa(
                f"Par desconhecido: {par_id}. Disponíveis: {', '.join(p['id'] for p in PARES)}."
            )
        if self.respostas[par_id] is not None:
            return Resposta.recusa(f"O par {par_id} já foi classificado.")

        correto = par["equivalentes"] is equivalentes
        self.respostas[par_id] = equivalentes
        if not correto:
            esperado = "equivalentes" if par["equivalentes"] else "distintos"
            return Resposta.recusa(
                f"Classificação incorreta para {par_id}. Os estados são {esperado}. "
                f"{par['explicacao']}"
            )

        self.log.append(f"{par_id}: classificado como "
                        f"{'equivalentes' if equivalentes else 'distintos'}")
        if all(valor is not None for valor in self.respostas.values()):
            acertos = [
                par_["id"]
                for par_ in PARES
                if self.respostas[par_["id"]] == par_["equivalentes"]
            ]
            if len(acertos) == len(PARES):
                self.objetivos["classificacao"] = True
                return Resposta.aceita(
                    f"Correto. {par['explicacao']} "
                    "Os três pares foram classificados; prossiga para a árvore."
                )
        return Resposta.aceita(f"Correto. {par['explicacao']}")

    # ------------------------------------------------------------ tarefa 2

    def inserir(self, posicao: str, pistas=(), energia: int = 5) -> Resposta:
        """Insere um estado na AVL pela chave canônica."""
        estado = Estado(posicao, tuple(pistas), (), energia)
        chave = estado.chave

        self._altura_antes = self.avl.altura
        self._texto_antes = self.avl.para_texto()

        resultado = self.avl.inserir(chave)
        if not resultado.inserido:
            return Resposta.aviso(
                f"O estado [{chave}] já está na árvore: chave repetida, nada foi alterado. "
                "(E a recusa esperada na tarefa 4.)",
                duplicata=True,
            )

        self.objetivos["insercao"] = True
        self.log.append(f"inserido [{chave}]")

        mensagem = (
            f"Estado [{chave}] inserido. Altura da árvore: {self.avl.altura}. "
        )
        if resultado.rotacoes:
            self.objetivos["rotacao"] = True
            tipos = [evento["tipo"] for evento in self.avl.eventos[-resultado.rotacoes:]]
            self.eventos_de_rotacao.append(
                {
                    "chave": chave,
                    "tipos": tipos,
                    "antes": self._texto_antes,
                    "depois": self.avl.para_texto(),
                    "altura_antes": self._altura_antes,
                    "altura_depois": self.avl.altura,
                }
            )
            mensagem += (
                f"Rotação necessária: {', '.join(tipos)}. "
                "A árvore foi rebalanceada (veja o desenho antes e depois)."
            )
        return Resposta.aceita(
            mensagem,
            chave=chave,
            rotacoes=resultado.rotacoes,
            altura=self.avl.altura,
        )

    def inserir_sequencia_de_rotacao(self) -> Resposta:
        """Insere a sequência curtida que provoca rotação, para demonstração."""
        mensagens = []
        for posicao, pistas, energia in SEQUENCIA_ROTACAO:
            resposta = self.inserir(posicao, pistas, energia)
            if not resposta.ok and not resposta.dados.get("duplicata"):
                return resposta
            mensagens.append(resposta.mensagem)
        if not self.objetivos["rotacao"]:
            return Resposta.aviso(
                "A sequência foi inserida, mas nenhuma rotação foi necessária. "
                "Tente outra ordem de inserção."
            )
        return Resposta.aceita(" ".join(mensagens))

    # ------------------------------------------------------------ tarefa 3

    def desenho(self) -> str:
        """Árvore em texto, com altura e fator de balanceamento em cada no."""
        return self.avl.para_texto()

    def desenho_da_ultima_rotacao(self) -> str:
        """Desenho antes e depois da última rotação, como a seção 8.3 pede.

        Usa `AVL.para_texto()`, o mesmo renderizador exibido na tela: assim o
        relatório e a interface mostram exatamente o mesmo desenho.
        """
        if not self.eventos_de_rotacao:
            return "Nenhuma rotação ocorreu ainda."
        evento = self.eventos_de_rotacao[-1]
        return "\n".join(
            [
                f"Rotação {', '.join(evento['tipos'])} ao inserir [{evento['chave']}]",
                f"Antes (altura {evento['altura_antes']}):",
                evento["antes"] or "(árvore vazia)",
                f"Depois (altura {evento['altura_depois']}):",
                evento["depois"] or "(árvore vazia)",
            ]
        )

    # ------------------------------------------------------------ tarefa 4

    def tentar_duplicata(self, chave: str | None = None) -> Resposta:
        """Tenta inserir uma chave que já existe; espera-se a recusa."""
        if self.avl.tamanho == 0:
            return Resposta.recusa(
                "A árvore está vazia: insira estados antes de testar uma chave repetida."
            )
        alvo = chave if chave is not None else self.avl.em_ordem()[0]
        resultado = self.avl.inserir(alvo)
        if resultado.inserido:
            return Resposta.recusa(
                f"A chave [{alvo}] foi aceita, mas já existia: houve falha no controle de duplicata."
            )
        self.objetivos["duplicata"] = True
        self.log.append(f"duplicata recusada [{alvo}]")
        return Resposta.aceita(
            f"Chave repetida recusada: [{alvo}] já estava na árvore e nada foi alterado. "
            f"Tamanho continua {self.avl.tamanho}."
        )

    # ------------------------------------------------------------ tarefa 5

    def buscar(self, chave: str) -> Resposta:
        """Busca uma chave e registra o caminho percorrido."""
        resultado = self.avl.buscar(chave)
        if resultado.encontrado:
            self.objetivos["busca_existente"] = True
            self.log.append(f"busca [{chave}] encontrada")
            return Resposta.aceita(
                f"Chave encontrada: [{chave}] em "
                f"{com_numero(resultado.comparacoes, 'comparação', 'comparações')}. "
                f"Caminho: {' -> '.join(resultado.caminho)}.",
                comparacoes=resultado.comparacoes,
            )
        self.objetivos["busca_inexistente"] = True
        self.log.append(f"busca [{chave}] não encontrada")
        return Resposta.aviso(
            f"Chave não encontrada: [{chave}]. "
            f"O caminho percorrido foi {' -> '.join(resultado.caminho) or '(árvore vazia)'} "
            f"em {com_numero(resultado.comparacoes, 'comparação', 'comparações')}.",
            comparacoes=resultado.comparacoes,
        )

    # ------------------------------------------------------------ estado

    @property
    def resolvida(self) -> bool:
        return all(self.objetivos.values())

    def progresso(self) -> list[dict]:
        rotulos = {
            "classificacao": "classificar os três pares",
            "insercao": "inserir estados na árvore",
            "rotacao": "provocar uma rotação",
            "duplicata": "rejeitar uma chave repetida",
            "busca_existente": "buscar uma chave existente",
            "busca_inexistente": "buscar uma chave inexistente",
        }
        return [
            {"tarefa": rotulos[nome], "feita": feita, "id": nome}
            for nome, feita in self.objetivos.items()
        ]

    def resumo(self) -> dict:
        return {
            "tamanho": self.avl.tamanho,
            "altura": self.avl.altura,
            "rotacoes": dict(self.avl.rotacoes),
            "total_rotacoes": self.avl.total_rotacoes,
            "duplicadas": self.avl.duplicadas,
            "objetivos": dict(self.objetivos),
            "resolvida": self.resolvida,
        }
