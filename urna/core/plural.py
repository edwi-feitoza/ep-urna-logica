"""Concordância de número em português.

Existe porque a interface de texto exibe muitas contagens, e `"24 registro(s)"`
parece inacabado. Um jogo cuja interface É o texto não pode ter texto descuidado.

Fica em `core` (e não em `ui`) porque as mensagens de feedback nascem nas fases,
que não conhecem a camada de interface.
"""

from __future__ import annotations


def plural(quantidade: int, singular: str, plural_: str | None = None) -> str:
    """Devolve o substantivo concordando com a quantidade.

    O plural irregular precisa ser informado quando a regra do "s" não vale:

        plural(1, "registro")            -> "registro"
        plural(24, "registro")           -> "registros"
        plural(2, "opção", "opções")     -> "opções"
        plural(0, "opção", "opções")     -> "opções"
    """
    if quantidade == 1:
        return singular
    return plural_ if plural_ is not None else singular + "s"


def com_numero(quantidade: int, singular: str, plural_: str | None = None) -> str:
    """Devolve "N substantivo" já concordado: `com_número(1, "erro")` -> "1 erro"."""
    return f"{quantidade} {plural(quantidade, singular, plural_)}"
