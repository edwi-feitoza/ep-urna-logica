"""Fase 1 - O Arquivo Embaralhado.

Objetivo verificável: a auditoria aceita o lote quando ele está ordenado por
zona, depois seção, depois horário, e nenhum registro foi perdido ou duplicado.

O jogador escolhe um critério e um algoritmo. Critério de um só campo e
recusado, porque o enigma da seção 5.3 exige a chave composta: ha horários
repetidos em zonas diferentes, então ordenar apenas por horário deixa a ordem
exigida inválida.

Toda tentativa parte do lote embaralhado original: a jogada nunca destroi dados.
"""

from __future__ import annotations

from ..feedback import Resposta
from ..ordenacao import ALGORITMOS, ordenar
from ..registros import (
    CRITERIO_AUDITORIA,
    CRITERIOS,
    Registro,
    embaralhar,
    gerar_registros,
    mesmo_conjunto,
    verificar_ordem,
)


class Fase1:
    """Ordenação do lote de registros ficticios."""

    __slots__ = ("seed", "n", "original", "embaralhados", "ultimo", "tentativas", "resolvida")

    def __init__(self, *, seed: int = 2042, n: int = 24) -> None:
        self.seed = seed
        self.n = n
        self.reiniciar()

    def reiniciar(self, seed: int | None = None) -> None:
        if seed is not None:
            self.seed = seed
        self.original: list[Registro] = gerar_registros(self.n, self.seed)
        self.embaralhados: list[Registro] = embaralhar(self.original, self.seed)
        self.ultimo: dict | None = None
        self.tentativas: list[dict] = []
        self.resolvida = False

    # ------------------------------------------------------------ consulta

    @property
    def lote(self) -> list[Registro]:
        """Lote embaralhado, como o jogador o recebe."""
        return list(self.embaralhados)

    def criterios_disponiveis(self) -> list[dict]:
        return [
            {"id": c.id, "nome": c.nome, "correto": c.id == CRITERIO_AUDITORIA.id}
            for c in CRITERIOS.values()
        ]

    def algoritmos_disponiveis(self) -> list[dict]:
        return [
            {"id": a.id, "nome": a.nome, "complexidade": a.complexidade}
            for a in ALGORITMOS.values()
        ]

    # ------------------------------------------------------------ jogada

    def executar(self, algoritmo: str, criterio: str) -> Resposta:
        """Ordena o lote pelo critério escolhido e submete o resultado a auditoria."""
        if algoritmo not in ALGORITMOS:
            return Resposta.recusa(
                f"Algoritmo desconhecido: {algoritmo}. "
                f"Escolha entre {', '.join(ALGORITMOS)}."
            )
        if criterio not in CRITERIOS:
            return Resposta.recusa(
                f"Critério desconhecido: {criterio}. Escolha entre {', '.join(CRITERIOS)}."
            )

        escolhido = CRITERIOS[criterio]
        resultado = ordenar(algoritmo, self.embaralhados, escolhido.comparar)

        # Duas verificacoes independentes: o conjunto e a ordem exigida.
        integro = mesmo_conjunto(self.embaralhados, resultado.vetor)
        falha = verificar_ordem(resultado.vetor, CRITERIO_AUDITORIA)
        sucesso = integro and falha is None

        self.ultimo = {
            "algoritmo": algoritmo,
            "criterio": criterio,
            "vetor": resultado.vetor,
            "comparacoes": resultado.comparacoes,
            "movimentacoes": resultado.movimentacoes,
            "tempo_ms": resultado.tempo_ms,
            "sucesso": sucesso,
            "primeira_falha": falha,
        }
        self.tentativas.append(
            {
                "algoritmo": algoritmo,
                "criterio": criterio,
                "sucesso": sucesso,
            }
        )

        if not integro:
            return Resposta.recusa(
                "ERRO GRAVE: registros perdidos ou duplicados na ordenação. "
                "O lote não pode ser aceito."
            )

        if sucesso:
            self.resolvida = True
            return Resposta.sucesso(
                "Lote aceito pela auditoria: ordem correta por zona, depois seção, "
                "depois horário, e nenhum registro perdido. "
                f"{resultado.comparacoes} comparações e "
                f"{resultado.movimentacoes} movimentações.",
                comparacoes=resultado.comparacoes,
                movimentacoes=resultado.movimentacoes,
            )

        # Recusa explicada: aponta o primeiro ponto incorreto, com os dois registros.
        assert falha is not None
        dica = ""
        if criterio != CRITERIO_AUDITORIA.id:
            dica = (
                " O critério escolhido não é o exigido pela auditoria: "
                "ela aceita apenas zona, depois seção, depois horário."
            )
        return Resposta.recusa(
            f"A auditoria recusou o lote. Primeiro ponto incorreto: posição {falha.posicao} - "
            f"{falha.atual.descricao()} aparece depois de {falha.anterior.descricao()}, "
            f"mas deveria vir antes.{dica}",
            posicao=falha.posicao,
        )

    # ------------------------------------------------------------ apoio

    def comparar_algoritmos(self) -> list[dict]:
        """Roda os três algoritmos com a chave correta, para a comparação da seção 5.2.

        Disponível depois do selo: e a evidência de desempenho que o relatório
        precisa apresentar.
        """
        linhas: list[dict] = []
        for algoritmo in ALGORITMOS.values():
            resultado = ordenar(
                algoritmo.id, self.embaralhados, CRITERIO_AUDITORIA.comparar
            )
            linhas.append(
                {
                    "algoritmo": algoritmo.id,
                    "nome": algoritmo.nome,
                    "complexidade": algoritmo.complexidade,
                    "comparacoes": resultado.comparacoes,
                    "movimentacoes": resultado.movimentacoes,
                    "tempo_ms": resultado.tempo_ms,
                }
            )
        return linhas
