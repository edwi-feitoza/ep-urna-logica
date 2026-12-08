"""Ponto de entrada: `python3 -m urna`.

Opções de linha de comando, que sobrescrevem o arquivo de configuração
(`urna.json` na pasta atual, ou o caminho indicado em `--config`):

    --seed N              semente dos dados ficticios
    --mapa NOME           prototipo | oficial | extenso
    --modo-custódia MODO  dependência | ordem_parcial
    --liberar-fases       libera todas as fases (modo demonstração)
    --sem-cor             desliga as cores (também respeita NO_COLOR)
    --demo                joga uma partida completa automaticamente e sai

O modo `--demo` existe para a demonstração em sala e para conferir que o jogo
inteiro funciona sem digitar nada.
"""

from __future__ import annotations

import argparse
import sys

from .core.config import MODOS_DE_CUSTODIA, Config, carregar
from .core.jogo import Jogo
from .dados.mapas import MAPAS
from .ui.app import App
from .ui.console import Console


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="urna",
        description="Urna Lógica: o enigma da eleição de Verídia. "
                    "Jogo de investigação eleitoral ficticia.",
    )
    parser.add_argument("--seed", type=int, default=None,
                        help="semente dos dados ficticios (padrão: 2042)")
    parser.add_argument("--mapa", choices=sorted(MAPAS), default=None,
                        help="mapa da Fase 3 e 5 (padrão: oficial)")
    parser.add_argument("--modo-custodia", choices=list(MODOS_DE_CUSTODIA), default=None,
                        help="regra da Fase 2 (padrão: dependência)")
    parser.add_argument("--liberar-fases", action="store_true", default=None,
                        help="libera todas as fases, para demonstração")
    parser.add_argument("--sem-cor", action="store_true",
                        help="desliga as cores do terminal")
    parser.add_argument("--config", default=None,
                        help="caminho do arquivo JSON de configuração")
    parser.add_argument("--demo", action="store_true",
                        help="joga uma partida completa automaticamente e sai")
    return parser


def montar_config(argumentos: argparse.Namespace) -> Config:
    return carregar(
        argumentos.config,
        seed=argumentos.seed,
        mapa=argumentos.mapa,
        modo_custodia=argumentos.modo_custodia,
        liberar_fases=argumentos.liberar_fases,
    )


def main(argv: list[str] | None = None) -> int:
    parser = construir_parser()
    argumentos = parser.parse_args(argv)

    try:
        config = montar_config(argumentos)
    except (ValueError, FileNotFoundError) as erro:
        print(f"erro de configuração: {erro}", file=sys.stderr)
        return 2

    console = Console(cor=False if argumentos.sem_cor else "auto")

    if argumentos.demo:
        from .ui.demo import rodar_demonstracao

        return rodar_demonstracao(config, console)

    jogo = Jogo(config)
    App(jogo, console).executar()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
