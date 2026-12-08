"""Configuração da partida.

Os valores podem vir de três lugares, nesta ordem de precedência:

  1. argumentos explicitos (linha de comando, quando existir);
  2. arquivo JSON de configuração;
  3. os padrões definidos nesta classe.

O motivo de existir: a **Fase 2 admite dois modos de regra** (ver
`docs/regras-das-fases.md`, seção 2). O modo `dependência` e o padrão e produz
uma única ordem válida de custódia. O modo `ordem_parcial` afrouxa uma das
restrições e passa a aceitar várias ordens. Trocar de modo não exige mexer em
código, apenas na configuração.

Exemplo de arquivo `urna.json`:

    {
      "seed": 2042,
      "mapa": "oficial",
      "modo_custódia": "ordem_parcial",
      "liberar_fases": false
    }
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, fields, replace
from pathlib import Path
from typing import Any

MODOS_DE_CUSTODIA = ("dependencia", "ordem_parcial")
MODO_CUSTODIA_PADRAO = "dependencia"

NOME_DO_ARQUIVO = "urna.json"


@dataclass(frozen=True, slots=True)
class Config:
    """Parametros da partida."""

    seed: int = 2042
    mapa: str = "oficial"
    modo_custodia: str = MODO_CUSTODIA_PADRAO
    n_registros: int = 24
    liberar_fases: bool = False
    max_estados: int = 200_000

    def __post_init__(self) -> None:
        if self.modo_custodia not in MODOS_DE_CUSTODIA:
            raise ValueError(
                f"modo de custódia inválido: {self.modo_custodia!r} "
                f"(esperado um de {', '.join(MODOS_DE_CUSTODIA)})"
            )
        if self.n_registros < 1:
            raise ValueError("n_registros precisa ser >= 1")
        if self.max_estados < 1:
            raise ValueError("max_estados precisa ser >= 1")

    def com(self, **alteracoes: Any) -> "Config":
        """Devolve uma cópia com alguns campos trocados."""
        return replace(self, **alteracoes)

    def para_dicionario(self) -> dict:
        return asdict(self)


CAMPOS = {campo.name for campo in fields(Config)}


def carregar(caminho: str | Path | None = None, **sobrescritas: Any) -> Config:
    """Monta a configuração lendo, se existir, um arquivo JSON.

    Chaves desconhecidas no arquivo são recusadas: um erro de digitação na
    configuração não pode ser ignorado em silencio.
    """
    valores: dict[str, Any] = {}

    caminho_efetivo = Path(caminho) if caminho is not None else None
    if caminho_efetivo is None:
        padrao = Path(NOME_DO_ARQUIVO)
        if padrao.is_file():
            caminho_efetivo = padrao

    if caminho_efetivo is not None:
        if not caminho_efetivo.is_file():
            raise FileNotFoundError(f"arquivo de configuração não encontrado: {caminho_efetivo}")
        try:
            conteudo = json.loads(caminho_efetivo.read_text(encoding="utf-8"))
        except json.JSONDecodeError as erro:
            raise ValueError(f"JSON inválido em {caminho_efetivo}: {erro}") from None
        if not isinstance(conteudo, dict):
            raise ValueError(f"{caminho_efetivo} deve conter um objeto JSON")
        desconhecidas = set(conteudo) - CAMPOS
        if desconhecidas:
            raise ValueError(
                f"chaves desconhecidas em {caminho_efetivo}: "
                f"{', '.join(sorted(desconhecidas))} (válidas: {', '.join(sorted(CAMPOS))})"
            )
        valores.update(conteudo)

    desconhecidas = set(sobrescritas) - CAMPOS
    if desconhecidas:
        raise ValueError(
            f"argumentos desconhecidos: {', '.join(sorted(desconhecidas))} "
            f"(válidos: {', '.join(sorted(CAMPOS))})"
        )
    valores.update({chave: valor for chave, valor in sobrescritas.items() if valor is not None})

    config = Config(**valores)

    # Import tardio: `dados.mapas` nao deve depender deste modulo.
    from urna.dados.mapas import MAPAS

    if config.mapa not in MAPAS:
        raise ValueError(
            f"mapa desconhecido: {config.mapa!r} (disponíveis: {', '.join(MAPAS)})"
        )
    return config
