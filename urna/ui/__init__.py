"""Camada de texto do jogo: menu, telas das fases e modo solver.

Nenhum modulo desta camada contem regra de jogo. Ela lê o estado das fases e
apresenta; as decisões ficam em `urna.core`.
"""

from .console import Console, ConsoleMudo

__all__ = ["Console", "ConsoleMudo"]
