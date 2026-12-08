"""Estado do jogo no mapa e as regras do cenario.

O enunciado (seção 7.3) exige que o estado considere mais do que a posição:

    Estado = (posição_atual, pistas_coletadas, portas_liberadas, energia_ou_custo)

Duas configurações na MESMA posição não são o mesmo estado se diferirem em
pistas, portas ou energia: com a pista de autenticação o jogador pode entrar no
Centro de Validação, sem ela não pode. E o enigma da Fase 4.

A chave do estado ordena pistas e portas, de modo que "coletar AUTH e depois
SEQ" e "coletar SEQ e depois AUTH" produzam a MESMA chave. A ordem de coleta não
muda o que o jogador pode fazer, então não pode distinguir estados.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable

from .grafo import Grafo


@dataclass(frozen=True, slots=True)
class Estado:
    """Configuração imutável do jogador no mapa."""

    posicao: str
    pistas: tuple[str, ...] = ()
    portas: tuple[str, ...] = ()
    energia: int = 0

    def __post_init__(self) -> None:
        # Ordena e remove repetidos para que a chave seja canonica: a ordem de
        # coleta nao deve distinguir estados equivalentes.
        object.__setattr__(self, "pistas", tuple(sorted(set(self.pistas))))
        object.__setattr__(self, "portas", tuple(sorted(set(self.portas))))
        if self.energia < 0:
            raise ValueError(f"energia não pode ser negativa: {self.energia}")

    def __str__(self) -> str:
        return self.chave()

    @property
    def chave(self) -> str:
        """Chave canônica e comparável: `posição|pistas|portas|energia`."""
        return (
            f"{self.posicao}|{'+'.join(self.pistas)}|"
            f"{'+'.join(self.portas)}|{self.energia}"
        )

    def tem_pista(self, pista: str) -> bool:
        return pista in self.pistas

    def tem_porta(self, porta: str) -> bool:
        return porta in self.portas

    def com_pista(self, pista: str, portas_novas: Iterable[str] = ()) -> "Estado":
        """Devolve um novo estado com a pista coletada e as portas que ela libera."""
        return Estado(
            self.posicao,
            self.pistas + (pista,),
            self.portas + tuple(portas_novas),
            self.energia,
        )

    def mover(self, destino: str, custo: int) -> "Estado":
        """Devolve um novo estado na posição `destino`, com a energia gasta."""
        return Estado(destino, self.pistas, self.portas, self.energia - custo)


@dataclass(frozen=True, slots=True)
class Movimento:
    """Resultado de uma tentativa de movimento.

    Uma tentativa recusada devolve `ok=False`, um `código` estável (útil para
    teste) e um `motivo` em portugues, pronto para ser mostrado ao jogador.
    """

    ok: bool
    codigo: str = ""
    motivo: str = ""
    estado: Estado | None = None
    custo: int = 0
    pista_coletada: str | None = None

    def __bool__(self) -> bool:
        return self.ok


# Codigos de recusa. Sao estaveis: os testes verificam o codigo, a interface
# mostra o motivo.
VERTICE_INEXISTENTE = "VERTICE_INEXISTENTE"
SEM_CONEXAO = "SEM_CONEXAO"
PORTA_BLOQUEADA = "PORTA_BLOQUEADA"
SEM_ENERGIA = "SEM_ENERGIA"
MOVIMENTO_INVALIDO = "MOVIMENTO_INVALIDO"


@dataclass(frozen=True, slots=True)
class Porta:
    """Porta que guarda um vertice e exige uma pista para ser atravessada."""

    id: str
    guarda: str
    requer: str

    def descricao(self) -> str:
        return f"porta {self.id} (exige a pista {self.requer})"


class Cenario:
    """Mapa do jogo: grafo mais as regras de pistas, portas, energia e objetivo.

    As regras são as mesmas para o modo manual e para o solver. Não existe
    caminho alternativo de validação: o solver chama `sucessores`, que chama
    `tentar_mover`, que e a função que válida a jogada do jogador.

    Regras formais, que precisam constar do relatório:

      R1  Só e possível mover entre locais ligados por uma conexão.
      R2  Entrar num local guardado por uma porta exige que a porta esteja liberada.
      R3  Cada movimento custa o peso da conexão e exige energia suficiente.
      R4  Ao entrar num local com pista, a pista e coletada e libera as portas
          que dependem dela.
      R5  O objetivo é estar no destino com todas as pistas exigidas.
    """

    __slots__ = (
        "id",
        "nome",
        "descricao",
        "inicio",
        "destino",
        "energia_inicial",
        "requisitos",
        "portas",
        "grafo",
        "pista_em",
        "_porta_por_vertice",
    )

    def __init__(self, definicao: dict) -> None:
        self.id: str = definicao["id"]
        self.nome: str = definicao["nome"]
        self.descricao: str = definicao.get("descricao", "")
        self.inicio: str = definicao["inicio"]
        self.destino: str = definicao["destino"]
        self.energia_inicial: int = definicao["energia"]
        self.requisitos: tuple[str, ...] = tuple(definicao.get("requisitos", ()))
        self.portas: tuple[Porta, ...] = tuple(
            Porta(p["id"], p["guarda"], p["requer"]) for p in definicao.get("portas", ())
        )

        self.grafo = Grafo(dirigido=False)
        self.pista_em: dict[str, str] = {}
        for vertice in definicao["vertices"]:
            self.grafo.adicionar_vertice(vertice["id"], vertice)
            if vertice.get("pista"):
                self.pista_em[vertice["id"]] = vertice["pista"]
        for aresta in definicao["arestas"]:
            origem, destino = aresta[0], aresta[1]
            peso = aresta[2] if len(aresta) > 2 else 1
            self.grafo.adicionar_aresta(origem, destino, peso)

        self._porta_por_vertice: dict[str, Porta] = {p.guarda: p for p in self.portas}

        self._validar_definicao()

    # ------------------------------------------------------------ validacao

    def _validar_definicao(self) -> None:
        """Falha cedo se o mapa estiver mal formado. Um mapa quebrado e erro de dados."""
        if not self.grafo.tem_vertice(self.inicio):
            raise ValueError(f"o inicio {self.inicio!r} não existe no grafo de {self.id}")
        if not self.grafo.tem_vertice(self.destino):
            raise ValueError(f"o destino {self.destino!r} não existe no grafo de {self.id}")
        for porta in self.portas:
            if not self.grafo.tem_vertice(porta.guarda):
                raise ValueError(f"a porta {porta.id} guarda um vertice inexistente: {porta.guarda}")
        pistas_no_mapa = set(self.pista_em.values())
        for pista in self.requisitos:
            if pista not in pistas_no_mapa:
                raise ValueError(f"o requisito {pista!r} não existe em nenhum vertice de {self.id}")
        for porta in self.portas:
            if porta.requer not in pistas_no_mapa:
                raise ValueError(f"a porta {porta.id} exige uma pista inexistente: {porta.requer}")
        if self.destino not in self.grafo.alcancaveis(self.inicio):
            raise ValueError(f"o destino de {self.id} não é alcançável a partir do inicio")

    # ------------------------------------------------------------ consulta

    def __repr__(self) -> str:
        return (
            f"Cenario({self.id!r}, V={self.grafo.num_vertices}, "
            f"A={self.grafo.num_arestas}, pistas={len(self.pista_em)})"
        )

    def nome_de(self, vertice: str) -> str:
        """Nome legível do local, com o identificador entre parênteses."""
        nome = self.grafo.meta(vertice).get("nome")
        return f"{nome} ({vertice})" if nome else vertice

    def porta_que_guarda(self, vertice: str) -> Porta | None:
        return self._porta_por_vertice.get(vertice)

    def pista_do_vertice(self, vertice: str) -> str | None:
        return self.pista_em.get(vertice)

    # ------------------------------------------------------------ regras

    def _coletar(self, estado: Estado) -> Estado:
        """R4: coleta a pista do local atual e libera as portas que dependem dela."""
        pista = self.pista_em.get(estado.posicao)
        if pista is None or estado.tem_pista(pista):
            return estado
        portas_liberadas = tuple(p.id for p in self.portas if p.requer == pista)
        return estado.com_pista(pista, portas_liberadas)

    def estado_inicial(self) -> Estado:
        """Estado de partida, já com eventuais pistas do local inicial."""
        return self._coletar(Estado(self.inicio, (), (), self.energia_inicial))

    def construir_estado(
        self, posicao: str, pistas: Iterable[str], energia: int
    ) -> Estado:
        """Monta um estado coerente: as portas são derivadas das pistas."""
        pistas_t = tuple(pistas)
        portas = tuple(p.id for p in self.portas if p.requer in pistas_t)
        return Estado(posicao, pistas_t, portas, energia)

    def tentar_mover(self, estado: Estado, destino: str) -> Movimento:
        """Aplica R1, R2 e R3. Nunca altera o estado recebido."""
        if not self.grafo.tem_vertice(destino):
            return Movimento(
                False,
                VERTICE_INEXISTENTE,
                f'O local "{destino}" não existe no mapa.',
            )

        conexao = self.grafo.peso(estado.posicao, destino)
        if conexao is None:
            return Movimento(
                False,
                SEM_CONEXAO,
                f"Não há conexão direta entre {self.nome_de(estado.posicao)} "
                f"e {self.nome_de(destino)}.",
            )

        porta = self.porta_que_guarda(destino)
        if porta is not None and not estado.tem_porta(porta.id):
            return Movimento(
                False,
                PORTA_BLOQUEADA,
                f"A {porta.descricao()} bloqueia a entrada em {self.nome_de(destino)}. "
                f"Colete a pista {porta.requer} antes.",
            )

        if estado.energia < conexao:
            return Movimento(
                False,
                SEM_ENERGIA,
                f"Energia insuficiente: o trajeto custa {conexao} e restam "
                f"{estado.energia}.",
            )

        # A pista coletada e a do vertice de destino, e somente se ainda nao
        # estiver no conjunto. Comparar com `pistas[-1]` estaria errado: o
        # `Estado` ordena as pistas para a chave ser canonica, entao o ultimo
        # elemento e o ultimo em ordem alfabetica, nao o recem-coletado.
        pista_do_destino = self.pista_em.get(destino)
        ja_tinha = pista_do_destino is not None and estado.tem_pista(pista_do_destino)
        novo = self._coletar(estado.mover(destino, conexao))
        coletada = None if ja_tinha else pista_do_destino
        return Movimento(
            True,
            "",
            "",
            estado=novo,
            custo=conexao,
            pista_coletada=coletada,
        )

    def eh_objetivo(self, estado: Estado) -> bool:
        """R5: estar no destino com todas as pistas exigidas."""
        return estado.posicao == self.destino and all(
            estado.tem_pista(p) for p in self.requisitos
        )

    def pistas_faltantes(self, estado: Estado) -> list[str]:
        return [p for p in self.requisitos if not estado.tem_pista(p)]

    def sucessores(self, estado: Estado) -> list[tuple[str, Estado]]:
        """Estados alcançáveis em um movimento, como pares (ação, estado).

        Esta função e o único caminho de geração de vizinhos. O solver a usa
        diretamente, o que garante que ele não pode aceitar um caminho que o
        modo manual recusaria (seção 13, etapa 11).
        """
        saida: list[tuple[str, Estado]] = []
        for conexao in self.grafo.vizinhos(estado.posicao):
            movimento = self.tentar_mover(estado, conexao.destino)
            if movimento.ok:
                saida.append((conexao.destino, movimento.estado))
        return saida

    def acoes(self, estado: Estado) -> list[str]:
        """Ações válidas no estado, na ordem em que o jogador as ve."""
        return [destino for destino, _ in self.sucessores(estado)]

    def validar_caminho(self, caminho: list[str]) -> dict:
        """Revalida um caminho inteiro pelas mesmas regras.

        Serve para conferir a rota que o jogador percorreu na Fase 3 antes de
        usa-la como evidência na Fase 5, e para validar a saida do solver com um
        critério independente do algoritmo de busca que a produziu.
        """
        if not caminho or caminho[0] != self.inicio:
            return {
                "valido": False,
                "passo": 0,
                "motivo": f"O caminho deve começar em {self.nome_de(self.inicio)}.",
                "estado_final": self.estado_inicial(),
                "custo": 0,
            }

        estado = self.estado_inicial()
        custo = 0
        for indice in range(1, len(caminho)):
            movimento = self.tentar_mover(estado, caminho[indice])
            if not movimento.ok:
                return {
                    "valido": False,
                    "passo": indice,
                    "motivo": movimento.motivo,
                    "estado_final": estado,
                    "custo": custo,
                }
            estado = movimento.estado
            custo += movimento.custo

        atingiu = self.eh_objetivo(estado)
        faltantes = self.pistas_faltantes(estado)
        if atingiu:
            motivo = ""
        elif estado.posicao != self.destino:
            motivo = (
                f"O caminho termina em {self.nome_de(estado.posicao)}, "
                f"não em {self.nome_de(self.destino)}."
            )
        else:
            motivo = (
                "O caminho chega ao destino sem todas as pistas exigidas "
                f"(faltam: {', '.join(faltantes) or '-'})."
            )
        return {
            "valido": atingiu,
            "passo": len(caminho),
            "motivo": motivo,
            "estado_final": estado,
            "custo": custo,
        }

    def problema(self, inicial: Estado | None = None):
        """Adaptador para o motor de busca generico.

        O problema é descrito por quatro coisas: estado inicial, função de chave,
        teste de objetivo e gerador de sucessores. E o que permite que o mesmo
        motor resolva o mapa e, mais adiante, a custódia.
        """
        from .busca import Problema

        return Problema(
            inicial=inicial if inicial is not None else self.estado_inicial(),
            chave=lambda estado: estado.chave,
            objetivo=self.eh_objetivo,
            sucessores=self.sucessores,
        )
