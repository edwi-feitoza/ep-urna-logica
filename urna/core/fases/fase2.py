"""Fase 2 - A Central de Triagem.

O jogador movimenta evidências entre três estruturas: a **fila** de entrada
(FIFO), a **pilha** temporaria (LIFO) e a **lista** de custódia, além do
descarte. O historico de jogadas e outra pilha, que alimenta o desfazer.

**O enigma.** Cada evidência da cadeia declara de quais outras depende. Uma
evidência só entra na custódia quando tudo de que depende já esta la. No modo
padrão (`dependência`) isso produz uma única ordem válida, que e exatamente a
sequência sugerida no enunciado: E2 -> E4 -> E1 -> E6. O modo `ordem_parcial`
retira uma das exigências e passa a aceitar seis ordens.

**O que a fase exige de verdade.** A fila entrega E1 antes de E2, então e
obrigatório empilhar E1 para alcançar E2. Sem isso a pilha seria decorativa. A
pilha tem capacidade limitada, e ha um beco sem saida real (empilhar E6 em vez
de aceita-lo), que só se resolve com o desfazer.

Todas as regras seguem o formato pedido na seção 6.3: uma função que recebe a
estrutura e o elemento e devolve {ok, motivo}. Nenhuma delas consulta "qual e a
posição esperada".
"""

from __future__ import annotations

from dataclasses import dataclass

from ..busca import Problema
from ..estruturas import Fila, ListaLigada, Pilha
from ..feedback import Resposta
from ...dados.evidencias import (
    CENARIO_PADRAO,
    CenarioCustodia,
    EVIDENCIA_POR_ID,
    cenario_por_modo,
)

ACOES: dict[str, dict] = {
    "F>P": {"origem": "F", "destino": "P", "rotulo": "Fila -> Pilha (guardar)"},
    "F>L": {"origem": "F", "destino": "L", "rotulo": "Fila -> Lista (aceitar)"},
    "F>D": {"origem": "F", "destino": "D", "rotulo": "Fila -> Descarte"},
    "P>L": {"origem": "P", "destino": "L", "rotulo": "Pilha -> Lista (aceitar do topo)"},
    "P>D": {"origem": "P", "destino": "D", "rotulo": "Pilha -> Descarte (do topo)"},
}


@dataclass(frozen=True, slots=True)
class Regra:
    """Resultado de uma validação de movimentação."""

    ok: bool
    motivo: str = ""

    def __bool__(self) -> bool:
        return self.ok


OK = Regra(True)


# --------------------------------------------------------------------- regras


def pode_guardar(pilha: Pilha, item: dict, cenario: CenarioCustodia) -> Regra:
    """A pilha temporaria tem capacidade limitada."""
    if pilha.tamanho >= cenario.capacidade_pilha:
        return Regra(
            False,
            f"A pilha temporária está cheia (capacidade {cenario.capacidade_pilha}). "
            "Aceite ou descarte o que está guardado antes de empilhar outra evidência.",
        )
    return OK


def pode_aceitar(lista: ListaLigada, item: dict, cenario: CenarioCustodia) -> Regra:
    """Uma evidência só entra na custódia quando suas dependências estão satisfeitas."""
    identificador = item["id"]

    if identificador in cenario.rascunhos:
        return Regra(
            False,
            f"{identificador} e um rascunho ({item['rotulo']}) e não faz parte da cadeia "
            "de custódia. Envie para o descarte.",
        )

    exigidos = cenario.requisitos.get(identificador, ())
    presentes = {registro["id"] for registro in lista}
    faltando = [exigido for exigido in exigidos if exigido not in presentes]
    if faltando:
        return Regra(
            False,
            f"{identificador} não pode entrar ainda: depende de "
            f"{', '.join(faltando)}, que não está na custódia.",
        )
    return OK


def pode_descartar(item: dict, cenario: CenarioCustodia) -> Regra:
    """Evidência da cadeia não pode ser descartada."""
    identificador = item["id"]
    if identificador not in cenario.rascunhos:
        return Regra(
            False,
            f"{identificador} faz parte da cadeia de custódia e não pode ser descartada.",
        )
    return OK


# --------------------------------------------------------------------- triagem


class Triagem:
    """Estado e regras de uma sessão da Central de Triagem."""

    __slots__ = ("cenario", "fila", "pilha", "lista", "descarte", "historico")

    def __init__(
        self,
        cenario: CenarioCustodia | None = None,
        *,
        modo: str | None = None,
    ) -> None:
        if cenario is not None and modo is not None:
            raise ValueError("informe o cenario OU o modo, não os dois")
        if cenario is None:
            cenario = cenario_por_modo(modo or CENARIO_PADRAO)
        self.cenario = cenario
        self.reiniciar()

    def __repr__(self) -> str:
        return (
            f"Triagem({self.cenario.id!r}, fila={len(self.fila)}, "
            f"pilha={len(self.pilha)}, lista={len(self.lista)})"
        )

    def reiniciar(self) -> None:
        self.fila: Fila = Fila()
        self.pilha: Pilha = Pilha()
        self.lista: ListaLigada = ListaLigada()
        self.descarte: Pilha = Pilha()
        self.historico: Pilha = Pilha()
        for identificador in self.cenario.entrada:
            self.fila.enfileirar(EVIDENCIA_POR_ID[identificador])

    # ------------------------------------------------------------ consulta

    def _item(self, origem: str) -> dict | None:
        return self.fila.primeiro() if origem == "F" else self.pilha.topo()

    def acoes_possiveis(self) -> list[dict]:
        """Ações que o jogador pode tentar agora, com o motivo de cada recusa.

        A interface usa isto para montar o menu e para explicar, antes da jogada,
        por que uma opção está indisponível.
        """
        saida: list[dict] = []
        for codigo, definicao in ACOES.items():
            item = self._item(definicao["origem"])
            if item is None:
                continue
            regra = self._validar(codigo, item)
            saida.append(
                {
                    "codigo": codigo,
                    "rotulo": definicao["rotulo"],
                    "item": item["id"],
                    "disponivel": regra.ok,
                    "motivo": regra.motivo,
                }
            )
        return saida

    def _validar(self, acao: str, item: dict) -> Regra:
        destino = ACOES[acao]["destino"]
        if destino == "P":
            return pode_guardar(self.pilha, item, self.cenario)
        if destino == "L":
            return pode_aceitar(self.lista, item, self.cenario)
        return pode_descartar(item, self.cenario)

    @property
    def custodia(self) -> list[str]:
        return [item["id"] for item in self.lista]

    @property
    def cadeia_completa(self) -> bool:
        return set(self.custodia) == set(self.cenario.cadeia)

    def concluida(self) -> bool:
        """Fase cumprida: fila e pilha vazias, cadeia completa, rascunhos descartados."""
        return (
            len(self.fila) == 0
            and len(self.pilha) == 0
            and self.cadeia_completa
            and len(self.lista) == len(self.cenario.cadeia)
            and set(item["id"] for item in self.descarte) == set(self.cenario.rascunhos)
        )

    def ordem_valida(self, ordem: list[str] | None = None) -> bool:
        """Confere se uma ordem de custódia respeita as dependências do cenario."""
        sequencia = ordem if ordem is not None else self.custodia
        posicao = {item: indice for indice, item in enumerate(sequencia)}
        if set(sequencia) != set(self.cenario.cadeia):
            return False
        return all(
            posicao[exigido] < posicao[item]
            for item, exigidos in self.cenario.requisitos.items()
            for exigido in exigidos
        )

    # ------------------------------------------------------------ jogadas

    def executar(self, acao: str) -> Resposta:
        """Executa uma movimentação. Jogada inválida não altera nenhuma estrutura."""
        definicao = ACOES.get(acao)
        if definicao is None:
            return Resposta.recusa(
                f"Ação desconhecida: {acao}. Disponíveis: {', '.join(ACOES)}."
            )

        origem = definicao["origem"]
        item = self._item(origem)
        if item is None:
            nome = "A fila de entrada" if origem == "F" else "A pilha temporaria"
            return Resposta.recusa(f"{nome} está vazia: não há o que mover.")

        regra = self._validar(acao, item)
        if not regra.ok:
            return Resposta.recusa(regra.motivo, item=item["id"])

        # Jogada valida: retira da origem e coloca no destino.
        if origem == "F":
            self.fila.desenfileirar()
        else:
            self.pilha.desempilhar()

        destino = definicao["destino"]
        if destino == "P":
            self.pilha.empilhar(item)
        elif destino == "L":
            self.lista.inserir_fim(item)
        else:
            self.descarte.empilhar(item)

        self.historico.empilhar({"acao": acao, "item": item})

        mensagem = f"{item['id']} movida: {definicao['rotulo']}."
        if self.concluida():
            return Resposta.sucesso(
                mensagem
                + " A cadeia de custódia está completa e na ordem correta: "
                + " -> ".join(self.custodia)
                + ".",
                custodia=self.custodia,
            )
        return Resposta.aceita(mensagem, item=item["id"])

    def desfazer(self) -> Resposta:
        """Reverte a jogada válida mais recente."""
        ultimo = self.historico.topo()
        if ultimo is None:
            return Resposta.recusa("Não há jogadas para desfazer.")

        acao = ultimo["acao"]
        item = ultimo["item"]
        definicao = ACOES[acao]
        destino = definicao["destino"]

        # Antes de reverter, confere que o topo do destino e o item esperado.
        if destino == "L":
            no_topo = self.lista.fim()
        elif destino == "P":
            no_topo = self.pilha.topo()
        else:
            no_topo = self.descarte.topo()
        if no_topo is None or no_topo["id"] != item["id"]:
            return Resposta.recusa(
                "O historico não corresponde ao estado atual: nada foi alterado."
            )

        self.historico.desempilhar()
        if destino == "L":
            self.lista.remover_fim()
        elif destino == "P":
            self.pilha.desempilhar()
        else:
            self.descarte.desempilhar()

        if definicao["origem"] == "F":
            self.fila.devolver_ao_inicio(item)
        else:
            self.pilha.empilhar(item)

        return Resposta.aceita(
            f"Desfeito: {item['id']} voltou para a origem ({definicao['rotulo']}).",
            item=item["id"],
        )

    # ------------------------------------------------------------ solver

    def snapshot(self) -> tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...], tuple[str, ...]]:
        """Instantaneo em identificadores. Pilhas vão da base para o topo."""
        return (
            tuple(item["id"] for item in self.fila),
            tuple(reversed([item["id"] for item in self.pilha])),
            tuple(self.custodia),
            tuple(reversed([item["id"] for item in self.descarte])),
        )

    @staticmethod
    def chave_de(snapshot) -> str:
        fila, pilha, lista, descarte = snapshot
        return (
            f"F:{','.join(fila)}|P:{','.join(pilha)}|"
            f"L:{','.join(lista)}|D:{','.join(descarte)}"
        )

    def chave(self) -> str:
        return self.chave_de(self.snapshot())

    @classmethod
    def restaurar(cls, cenario: CenarioCustodia, snapshot):
        """Reconstroi uma Triagem a partir de um instantaneo (usado pelo solver)."""
        triagem = cls(cenario)
        fila, pilha, lista, descarte = snapshot
        triagem.fila = Fila(EVIDENCIA_POR_ID[i] for i in fila)
        triagem.pilha = Pilha(EVIDENCIA_POR_ID[i] for i in pilha)
        triagem.lista = ListaLigada(EVIDENCIA_POR_ID[i] for i in lista)
        triagem.descarte = Pilha(EVIDENCIA_POR_ID[i] for i in descarte)
        triagem.historico = Pilha()
        return triagem

    def problema(self) -> Problema:
        """Adaptador para o motor de busca: mesmas regras do modo manual."""
        cenario = self.cenario

        def sucessores(snapshot):
            saida = []
            for acao in ACOES:
                tentativa = Triagem.restaurar(cenario, snapshot)
                if tentativa.executar(acao).ok:
                    saida.append((acao, tentativa.snapshot()))
            return saida

        return Problema(
            inicial=self.snapshot(),
            chave=self.chave_de,
            objetivo=lambda snapshot: Triagem.restaurar(cenario, snapshot).concluida(),
            sucessores=sucessores,
        )

    def descricao_das_estruturas(self) -> dict:
        """Estado atual pronto para exibição."""
        return {
            "fila": [item["id"] for item in self.fila],
            "pilha": [item["id"] for item in self.pilha],  # do topo para a base
            "lista": self.custodia,
            "descarte": [item["id"] for item in self.descarte],
            "modo": self.cenario.id,
        }
