"""Fase 5 - A Auditoria Final.

Integra tudo, **refazendo do zero**: a fase gera o próprio arquivo, e o jogador
seleciona o lote, ordena, monta a custódia e percorre a trilha outra vez. Nada e
herdado das fases anteriores — o que se aproveita são os mesmos modulos e as
mesmas regras, não o estado.

Os cinco passos, em ordem obrigatória:

  1. selecionar o lote de registros a auditar;
  2. ordenar o lote pela chave composta;
  3. montar a custódia das evidências;
  4. percorrer a trilha no mapa;
  5. emitir o relatório de consistência.

O relatório avalia seis regras. Ele só é **consistente** se todas passarem.
"""

from __future__ import annotations

from ..busca import buscar
from ..cenario import Cenario
from ..feedback import Resposta
from ..plural import com_numero, plural
from ..registros import (
    CRITERIO_AUDITORIA,
    OPCOES,
    Registro,
    embaralhar,
    gerar_registros,
    mesmo_conjunto,
    verificar_ordem,
)
from ...dados.mapas import MAPAS, MAPA_PADRAO
from .fase2 import Triagem
from .fase3 import Fase3

ETAPAS = (
    "1. Selecionar o lote",
    "2. Ordenar o lote",
    "3. Montar a custódia",
    "4. Percorrer a trilha",
    "5. Emitir o relatório",
)

MINIMO_DE_REGISTROS = 3


class Fase5:
    """Auditoria final: cinco passos e um relatório de seis regras."""

    __slots__ = (
        "seed",
        "mapa_nome",
        "modo_custodia",
        "n_registros",
        "arquivo",
        "lote",
        "ordenado",
        "triagem",
        "trilha",
        "relatorio",
        "etapa",
    )

    def __init__(
        self,
        *,
        seed: int = 2042,
        mapa: str = MAPA_PADRAO,
        modo_custodia: str = "dependencia",
        n_registros: int = 24,
    ) -> None:
        self.seed = seed
        self.mapa_nome = mapa
        self.modo_custodia = modo_custodia
        self.n_registros = n_registros
        self.reiniciar()

    def reiniciar(self) -> None:
        # Arquivo proprio: derivado da seed, mas com deslocamento para nao ser
        # identico ao da Fase 1 (a auditoria nao reaproveita o lote anterior).
        self.arquivo: list[Registro] = embaralhar(
            gerar_registros(self.n_registros, self.seed + 977),
            self.seed + 31,
        )
        self.lote: list[Registro] | None = None
        self.ordenado: list[Registro] | None = None
        self.triagem: Triagem | None = None
        self.trilha: Fase3 | None = None
        self.relatorio: dict | None = None
        self.etapa = 1

    # ------------------------------------------------------------ consulta

    def arquivo_por_zona(self) -> dict[str, list[Registro]]:
        """Arquivo disponível, agrupado por zona, para o jogador escolher o lote."""
        grupos: dict[str, list[Registro]] = {}
        for registro in self.arquivo:
            grupos.setdefault(registro.zona, []).append(registro)
        return dict(sorted(grupos.items()))

    @property
    def resolvida(self) -> bool:
        return self.relatorio is not None and self.relatorio["consistente"]

    def etapas(self) -> list[dict]:
        return [
            {"numero": numero, "rotulo": rotulo, "concluida": numero < self.etapa}
            for numero, rotulo in enumerate(ETAPAS, start=1)
        ]

    def resumo(self) -> dict:
        return {
            "etapa": self.etapa,
            "total_etapas": len(ETAPAS),
            "lote": len(self.lote) if self.lote else 0,
            "ordenado": self.ordenado is not None,
            "custodia": self.triagem.concluida() if self.triagem else False,
            "trilha": self.trilha.concluida if self.trilha else False,
            "relatorio": self.relatorio,
            "resolvida": self.resolvida,
        }

    # ------------------------------------------------------------ etapa 1

    def selecionar_lote(self, zonas: list[str] | None = None) -> Resposta:
        """Escolhe quais registros entram na auditoria.

        `zonas=None` significa o arquivo inteiro. A escolha tem consequência: um
        lote sem registros divergentes não exercita a conciliação e reprova na
        regra R3 do relatório.
        """
        if self.etapa != 1 and self.lote is not None:
            return Resposta.recusa(
                "O lote já foi selecionado. Reinicie a fase para escolher outro."
            )

        if zonas is None:
            lote = list(self.arquivo)
        else:
            zonas_txt = {str(zona).zfill(2) for zona in zonas}
            desconhecidas = zonas_txt - set(self.arquivo_por_zona())
            if desconhecidas:
                return Resposta.recusa(
                    f"{com_numero(len(desconhecidas), 'Zona', 'Zonas')} "
                    f"{plural(len(desconhecidas), 'inexistente', 'inexistentes')} no arquivo: "
                    f"{', '.join(sorted(desconhecidas))}."
                )
            lote = [r for r in self.arquivo if r.zona in zonas_txt]

        if len(lote) < MINIMO_DE_REGISTROS:
            return Resposta.recusa(
                f"O lote tem {com_numero(len(lote), 'registro')}; a auditoria exige pelo menos "
                f"{MINIMO_DE_REGISTROS}."
            )

        self.lote = lote
        self.etapa = 2
        divergentes = sum(1 for r in lote if r.status == "DIVERGENTE")
        detalhe = (
            f" {com_numero(divergentes, 'registro')} "
            f"{plural(divergentes, 'marcado', 'marcados')} como DIVERGENTE." if divergentes else
            " Nenhum registro DIVERGENTE: a conciliação não será exercitada."
        )
        return Resposta.aceita(
            f"Lote selecionado: {com_numero(len(lote), 'registro')}.{detalhe}", tamanho=len(lote)
        )

    # ------------------------------------------------------------ etapa 2

    def ordenar_lote(self, algoritmo: str = "merge") -> Resposta:
        """Ordena o lote pela chave composta exigida pela auditoria."""
        if self.lote is None:
            return Resposta.recusa("Selecione o lote antes de ordenar.")
        if self.ordenado is not None:
            return Resposta.recusa("O lote já foi ordenado; prossiga para a custódia.")

        from ..ordenacao import ALGORITMOS, ordenar

        if algoritmo not in ALGORITMOS:
            return Resposta.recusa(
                f"Algoritmo desconhecido: {algoritmo}. Disponíveis: {', '.join(ALGORITMOS)}."
            )

        resultado = ordenar(algoritmo, self.lote, CRITERIO_AUDITORIA.comparar)
        falha = verificar_ordem(resultado.vetor, CRITERIO_AUDITORIA)
        if falha is not None:
            return Resposta.recusa(
                f"A ordenação falhou: posição {falha.posicao} - "
                f"{falha.atual.descricao()} deveria vir antes de "
                f"{falha.anterior.descricao()}."
            )

        self.ordenado = resultado.vetor
        self.etapa = 3
        self.triagem = Triagem(modo=self.modo_custodia)
        return Resposta.aceita(
            f"Lote ordenado com {ALGORITMOS[algoritmo].nome}: "
            f"{resultado.comparacoes} comparações e "
            f"{resultado.movimentacoes} movimentações. Agora monte a custódia.",
            comparacoes=resultado.comparacoes,
        )

    # ------------------------------------------------------------ etapa 3

    def jogar_custodia(self, acao: str) -> Resposta:
        """Delega uma jogada a Central de Triagem da Fase 5."""
        if self.triagem is None:
            return Resposta.recusa("Ordene o lote antes de montar a custódia.")
        resposta = self.triagem.executar(acao)
        if resposta.ok and self.triagem.concluida() and self.etapa == 3:
            self.etapa = 4
            self.trilha = Fase3(Cenario(MAPAS[self.mapa_nome]))
            return Resposta.aceita(
                resposta.mensagem + " Agora percorra a trilha no mapa."
            )
        return resposta

    def resolver_custodia(self, estrategia: str = "bfs") -> Resposta:
        """Deixa o solver montar a custódia (mesmas regras do modo manual)."""
        if self.triagem is None:
            return Resposta.recusa("Ordene o lote antes de montar a custódia.")
        resultado = buscar(
            self.triagem.problema(), estrategia=estrategia, registrar_arvore=False
        )
        if not resultado.encontrado:
            return Resposta.recusa(
                f"O solver ({estrategia}) não encontrou solução para a custódia."
            )
        for acao in resultado.acoes:
            self.triagem.executar(acao)
        self.etapa = 4
        self.trilha = Fase3(Cenario(MAPAS[self.mapa_nome]))
        return Resposta.aceita(
            f"Custódia montada pelo solver {estrategia} em {len(resultado.acoes)} jogadas: "
            f"{' -> '.join(self.triagem.custodia)}. Agora percorra a trilha.",
            acoes=resultado.acoes,
        )

    # ------------------------------------------------------------ etapa 4

    def mover_na_trilha(self, destino: str) -> Resposta:
        """Delega um movimento ao mapa da Fase 5."""
        if self.trilha is None:
            return Resposta.recusa("Conclua a custódia antes de percorrer a trilha.")
        resposta = self.trilha.mover(destino)
        if resposta.ok and self.trilha.concluida and self.etapa == 4:
            self.etapa = 5
            return Resposta.aceita(
                resposta.mensagem + " Agora emita o relatório de consistência."
            )
        return resposta

    def resolver_trilha(self, estrategia: str = "bfs") -> Resposta:
        """Deixa o solver percorrer a trilha (mesmas regras do modo manual)."""
        if self.trilha is None:
            return Resposta.recusa("Conclua a custódia antes de percorrer a trilha.")
        resultado = buscar(
            self.trilha.cenario.problema(), estrategia=estrategia, registrar_arvore=False
        )
        if not resultado.encontrado:
            return Resposta.recusa(f"O solver ({estrategia}) não encontrou trilha válida.")
        for acao in resultado.acoes:
            self.trilha.mover(acao)
        self.etapa = 5
        return Resposta.aceita(
            f"Trilha percorrida pelo solver {estrategia}: "
            f"{' -> '.join(self.trilha.caminho)} (custo {self.trilha.custo}). "
            "Agora emita o relatório.",
            caminho=list(self.trilha.caminho),
        )

    # ------------------------------------------------------------ etapa 5

    def emitir_relatorio(self) -> Resposta:
        """Avalia as seis regras e conclui a fase se todas passarem."""
        if self.lote is None or self.ordenado is None:
            return Resposta.recusa("Ordene o lote antes de emitir o relatório.")
        if self.triagem is None or not self.triagem.concluida():
            return Resposta.recusa("Conclua a custódia antes de emitir o relatório.")
        if self.trilha is None or not self.trilha.concluida:
            return Resposta.recusa("Conclua a trilha antes de emitir o relatório.")

        regras = self._avaliar_regras()
        consistente = all(regra["ok"] for regra in regras)
        self.relatorio = {
            "regras": regras,
            "consistente": consistente,
            "lote": len(self.ordenado),
            "custodia": self.triagem.custodia,
            "caminho": list(self.trilha.caminho),
            "custo": self.trilha.custo,
            "energia_inicial": self.trilha.cenario.energia_inicial,
            "estados_explorados": self.trilha.visitados.tamanho,
        }

        if consistente:
            self.etapa = len(ETAPAS) + 1
            return Resposta.sucesso(
                "Relatório de consistência emitido: as seis regras foram satisfeitas. "
                "A trilha de auditoria é reconstruível.",
                relatorio=self.relatorio,
            )

        falhas = [f"{r['id']}: {r['detalhe']}" for r in regras if not r["ok"]]
        return Resposta.recusa(
            "O relatório encontrou inconsistência: " + "; ".join(falhas), relatorio=self.relatorio
        )

    def _avaliar_regras(self) -> list[dict]:
        assert self.lote is not None and self.ordenado is not None
        assert self.triagem is not None and self.trilha is not None

        regras: list[dict] = []

        # R1 - identificadores unicos no lote
        ids = {registro.id for registro in self.ordenado}
        regras.append(
            {
                "id": "R1",
                "descricao": "Identificadores únicos no lote",
                "ok": len(ids) == len(self.ordenado),
                "detalhe": f"{len(ids)} únicos de {len(self.ordenado)}",
            }
        )

        # R2 - ordem exigida e nenhum registro perdido
        falha = verificar_ordem(self.ordenado, CRITERIO_AUDITORIA)
        integro = mesmo_conjunto(self.lote, self.ordenado)
        regras.append(
            {
                "id": "R2",
                "descricao": "Lote na ordem exigida e sem registro perdido",
                "ok": falha is None and integro,
                "detalhe": (
                    "ordem correta e conjunto preservado"
                    if falha is None and integro
                    else (
                        f"primeira falha na posição {falha.posicao}"
                        if falha is not None
                        else "registros perdidos ou duplicados"
                    )
                ),
            }
        )

        # R3 - conciliacao da apuracao simulada
        validos = [r for r in self.ordenado if r.status != "DIVERGENTE"]
        contagem: dict[str, int] = {}
        for registro in validos:
            contagem[registro.opcao] = contagem.get(registro.opcao, 0) + 1
        codigos_desconhecidos = [c for c in contagem if c not in OPCOES]
        soma = sum(contagem.values())
        r3_ok = soma == len(validos) and len(contagem) > 0 and not codigos_desconhecidos
        detalhe_r3 = (
            f"{com_numero(soma, 'voto')} em "
            f"{com_numero(len(contagem), 'opção', 'opções')}"
        )
        if codigos_desconhecidos:
            detalhe_r3 = (
                f"{com_numero(len(codigos_desconhecidos), 'código')} de opção "
                f"{plural(len(codigos_desconhecidos), 'desconhecido', 'desconhecidos')}: "
                f"{', '.join(codigos_desconhecidos)}"
            )
        elif len(contagem) == 0:
            detalhe_r3 = "nenhum registro não divergente no lote; conciliação não exercitada"
        regras.append(
            {
                "id": "R3",
                "descricao": "Conciliação da apuração simulada",
                "ok": r3_ok,
                "detalhe": detalhe_r3,
            }
        )

        # R4 - custodia na sequencia valida
        regras.append(
            {
                "id": "R4",
                "descricao": "Custódia na sequência exigida",
                "ok": self.triagem.concluida() and self.triagem.ordem_valida(),
                "detalhe": " -> ".join(self.triagem.custodia),
            }
        )

        # R5 - trilha valida pelas regras do mapa
        validacao = self.trilha.cenario.validar_caminho(self.trilha.caminho)
        regras.append(
            {
                "id": "R5",
                "descricao": "Trilha válida pelas regras do mapa",
                "ok": validacao["valido"],
                "detalhe": (
                    " -> ".join(self.trilha.caminho)
                    if validacao["valido"]
                    else validacao["motivo"]
                ),
            }
        )

        # R6 - custo dentro da energia
        energia_ok = validacao["valido"] and (
            validacao["custo"] <= self.trilha.cenario.energia_inicial
        )
        regras.append(
            {
                "id": "R6",
                "descricao": "Custo da trilha dentro da energia disponível",
                "ok": energia_ok,
                "detalhe": (
                    f"{validacao['custo']} de {self.trilha.cenario.energia_inicial}"
                    if validacao["valido"]
                    else "-"
                ),
            }
        )

        return regras
