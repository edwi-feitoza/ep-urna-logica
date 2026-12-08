"""Partida: as cinco fases, os selos e o historico de ações.

O `Jogo` não conhece a interface. Ele guarda o estado da partida, decide quais
fases estão desbloqueadas, concede selos quando a condição de sucesso de uma
fase e atingida e mantem o log de ações relevantes numa lista ligada (seção 3
do enunciado: "o jogo deve registrar o historico de ações relevantes").

As fases podem ser reiniciadas individualmente, sem perder os selos já
conquistados (seção 3: "o jogador deve conseguir reiniciar uma fase sem
reiniciar necessariamente todo o jogo").
"""

from __future__ import annotations

from .cenario import Cenario
from .config import Config
from .estruturas import ListaLigada
from .fases import Fase1, Fase3, Fase4, Fase5, Triagem
from ..dados.evidencias import rotulo_do_modo
from ..dados.mapas import MAPAS

FASES: tuple[dict, ...] = (
    {"n": 1, "nome": "O Arquivo Embaralhado", "selo": "Selo da Ordem"},
    {"n": 2, "nome": "A Central de Triagem", "selo": "Selo da Custódia"},
    {"n": 3, "nome": "O Mapa das Seções", "selo": "Selo da Rota"},
    {"n": 4, "nome": "O Cofre dos Estados", "selo": "Selo da Memória"},
    {"n": 5, "nome": "A Auditoria Final", "selo": "Selo da Verificação"},
)

LIMITE_DO_HISTORICO = 200


class Jogo:
    """Estado geral da partida."""

    __slots__ = ("config", "seed", "selos", "historico", "fase1", "fase2", "fase3", "fase4", "fase5")

    def __init__(self, config: Config | None = None) -> None:
        self.config = config or Config()
        self.reiniciar()

    def __repr__(self) -> str:
        return (
            f"Jogo(seed={self.seed}, selos={sorted(self.selos)}, "
            f"mapa={self.config.mapa!r})"
        )

    def reiniciar(self, config: Config | None = None) -> None:
        """Começa uma partida nova, com a seed e as opções atuais."""
        if config is not None:
            self.config = config
        self.seed = self.config.seed

        mapa = Cenario(MAPAS[self.config.mapa])
        self.fase1 = Fase1(seed=self.seed, n=self.config.n_registros)
        self.fase2 = Triagem(modo=self.config.modo_custodia)
        self.fase3 = Fase3(mapa)
        self.fase4 = Fase4(mapa)
        self.fase5 = Fase5(
            seed=self.seed,
            mapa=self.config.mapa,
            modo_custodia=self.config.modo_custodia,
            n_registros=self.config.n_registros,
        )

        self.selos: set[int] = set()
        self.historico: ListaLigada = ListaLigada()
        self.registrar(
            f"Nova partida (seed {self.seed}, mapa {self.config.mapa}, "
            f"custódia {rotulo_do_modo(self.config.modo_custodia)})."
        )

    # ------------------------------------------------------------ historico

    def registrar(self, mensagem: str) -> None:
        self.historico.inserir_fim(mensagem)
        if self.historico.tamanho > LIMITE_DO_HISTORICO:
            self.historico.remover_inicio()

    def ultimas_acoes(self, n: int = 8) -> list[str]:
        acoes = self.historico.para_lista()
        return acoes[-n:]

    # ------------------------------------------------------------ fases

    def fase(self, numero: int):
        """Devolve a instância da fase pelo número."""
        if numero not in (1, 2, 3, 4, 5):
            raise ValueError(f"fase inexistente: {numero}")
        return getattr(self, f"fase{numero}")

    def fase_desbloqueada(self, numero: int) -> bool:
        if self.config.liberar_fases:
            return True
        return numero == 1 or (numero - 1) in self.selos

    def reiniciar_fase(self, numero: int) -> bool:
        """Reinicia apenas a fase indicada. Os outros selos são mantidos."""
        if numero == 1:
            self.fase1.reiniciar()
        elif numero == 2:
            self.fase2.reiniciar()
        elif numero == 3:
            self.fase3.reiniciar()
        elif numero == 4:
            self.fase4.reiniciar()
        elif numero == 5:
            self.fase5.reiniciar()
        else:
            return False
        self.selos.discard(numero)
        self.registrar(f"Fase {numero} reiniciada.")
        return True

    # ------------------------------------------------------------ selos

    def _condicoes(self) -> dict[int, bool]:
        return {
            1: self.fase1.resolvida,
            2: self.fase2.concluida(),
            3: self.fase3.concluida,
            4: self.fase4.resolvida,
            5: self.fase5.resolvida,
        }

    def verificar_selos(self) -> list[dict]:
        """Concede os selos cuja condição de sucesso foi atingida."""
        condicoes = self._condicoes()
        novos: list[dict] = []
        for fase in FASES:
            if condicoes[fase["n"]] and fase["n"] not in self.selos:
                self.selos.add(fase["n"])
                novos.append(dict(fase))
                self.registrar(f"{fase['selo']} conquistado (Fase {fase['n']}).")
        return novos

    @property
    def cofre_aberto(self) -> bool:
        """O jogo termina quando os cinco selos foram obtidos."""
        return all(fase["n"] in self.selos for fase in FASES)

    def progresso(self) -> list[dict]:
        return [
            {
                "n": fase["n"],
                "nome": fase["nome"],
                "selo": fase["selo"],
                "conquistado": fase["n"] in self.selos,
                "desbloqueada": self.fase_desbloqueada(fase["n"]),
            }
            for fase in FASES
        ]

    def resumo(self) -> dict:
        return {
            "seed": self.seed,
            "mapa": self.config.mapa,
            "modo_custodia": self.config.modo_custodia,
            "selos": sorted(self.selos),
            "cofre_aberto": self.cofre_aberto,
            "progresso": self.progresso(),
        }
