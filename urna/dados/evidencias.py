"""Evidências ficticias e os cenarios de custódia da Fase 2.

O cenario declara, para cada evidência que entra na cadeia, **de quais outras ela
depende**. A partir dessa declaração a fase deriva a única ordem válida (modo
`dependência`) ou um conjunto de ordens válidas (modo `ordem_parcial`).

Dois modos coexistem de proposito, e a escolha e configuração, não código:

  - `dependência` (padrão): E4 exige E2, E1 exige E4, E6 exige E1. Sobra **uma**
    ordem válida: E2 -> E4 -> E1 -> E6, que e a sequência sugerida pelo enunciado.
    A narrativa sustenta cada elo: só se lacra uma urna autenticada, só se abre
    uma urna lacrada, e o boletim final só sai depois da ata.

  - `ordem_parcial`: a exigência "E1 exige E4" e retirada. Restam E4 exige E2 e
    E6 exige E1, o que admite **seis** ordens válidas. Serve para turmas ou
    demonstrações em que se quer várias respostas aceitas; a narrativa fica mais
    frouxa (a ata poderia ser redigida antes do lacre).

Nos dois modos as regras de movimentação entre estruturas são as mesmas.
"""

from __future__ import annotations

from dataclasses import dataclass

EVIDENCIAS: tuple[dict, ...] = (
    {"id": "E1", "rotulo": "Ata de abertura da urna", "tipo": "cadeia"},
    {"id": "E2", "rotulo": "Registro de autenticação da urna", "tipo": "cadeia"},
    {"id": "E3", "rotulo": "Planilha duplicada (cópia de rascunho)", "tipo": "rascunho"},
    {"id": "E4", "rotulo": "Termo de lacre da urna", "tipo": "cadeia"},
    {"id": "E5", "rotulo": "Boletim em rascunho", "tipo": "rascunho"},
    {"id": "E6", "rotulo": "Boletim final assinado", "tipo": "cadeia"},
)

EVIDENCIA_POR_ID: dict[str, dict] = {e["id"]: e for e in EVIDENCIAS}

ENTRADA_PADRAO: tuple[str, ...] = ("E1", "E2", "E3", "E4", "E5", "E6")


@dataclass(frozen=True, slots=True)
class CenarioCustodia:
    """Regras de uma sessão de custódia.

    `requisitos` mapeia cada evidência da cadeia para as evidências que precisam
    estar na lista antes dela. Evidência com conjunto vazio pode entrar a
    qualquer momento.
    """

    id: str
    nome: str
    descricao: str
    entrada: tuple[str, ...]
    requisitos: dict[str, tuple[str, ...]]
    rascunhos: frozenset[str]
    capacidade_pilha: int = 3

    def __post_init__(self) -> None:
        for item, exigidos in self.requisitos.items():
            if item not in EVIDENCIA_POR_ID:
                raise ValueError(f"evidência desconhecida nos requisitos: {item!r}")
            for exigido in exigidos:
                if exigido not in self.requisitos:
                    raise ValueError(
                        f"a evidência {item} exige {exigido}, que não está na cadeia"
                    )
                if exigido == item:
                    raise ValueError(f"a evidência {item} não pode exigir a si mesma")
        for rascunho in self.rascunhos:
            if rascunho not in EVIDENCIA_POR_ID:
                raise ValueError(f"rascunho desconhecido: {rascunho!r}")
            if rascunho in self.requisitos:
                raise ValueError(f"{rascunho} não pode ser rascunho e estar na cadeia")
        if not self.entrada:
            raise ValueError("a entrada da custódia não pode ser vazia")
        if self.capacidade_pilha < 1:
            raise ValueError("a capacidade da pilha precisa ser >= 1")
        if set(self.entrada) != set(EVIDENCIA_POR_ID):
            raise ValueError("a entrada deve conter todas as evidências, sem repetir")

    @property
    def cadeia(self) -> tuple[str, ...]:
        """Evidências que pertencem a cadeia de custódia."""
        return tuple(self.requisitos)

    def ordem_bruta(self) -> list[tuple[str, ...]]:
        """Todas as ordens válidas da cadeia, por forca bruta.

        Existe para a interface poder mostrar quantas soluções o modo admite e
        para os testes verificarem que o modo `dependência` tem exatamente uma.
        Não e usada durante o jogo.
        """
        from itertools import permutations

        itens = self.cadeia
        validas: list[tuple[str, ...]] = []
        for perm in permutations(itens):
            posicao = {item: indice for indice, item in enumerate(perm)}
            if all(
                posicao[exigido] < posicao[item]
                for item, exigidos in self.requisitos.items()
                for exigido in exigidos
            ):
                validas.append(perm)
        return validas


DEPENDENCIA = CenarioCustodia(
    id="dependencia",
    nome="Custódia por dependência (padrão)",
    descricao=(
        "Cada evidência exige as anteriores da cadeia: o lacre exige a autenticação, "
        "a ata exige o lacre e o boletim final exige a ata. Admite uma única ordem."
    ),
    entrada=ENTRADA_PADRAO,
    requisitos={
        "E2": (),
        "E4": ("E2",),
        "E1": ("E4",),
        "E6": ("E1",),
    },
    rascunhos=frozenset({"E3", "E5"}),
)

ORDEM_PARCIAL = CenarioCustodia(
    id="ordem_parcial",
    nome="Custódia por ordem parcial",
    descricao=(
        "A ata não exige o lacre, apenas a autenticação precede o lacre e o boletim "
        "final vem depois da ata. Admite seis ordens válidas."
    ),
    entrada=ENTRADA_PADRAO,
    requisitos={
        "E2": (),
        "E4": ("E2",),
        "E1": (),
        "E6": ("E1",),
    },
    rascunhos=frozenset({"E3", "E5"}),
)

CENARIOS: dict[str, CenarioCustodia] = {
    "dependencia": DEPENDENCIA,
    "ordem_parcial": ORDEM_PARCIAL,
}

CENARIO_PADRAO = "dependencia"

# O valor guardado na configuracao e um IDENTIFICADOR ("dependencia"), nao um
# rotulo. Quem exibe precisa do rotulo, senao o jogador le um nome de variavel.
ROTULOS_DO_MODO: dict[str, str] = {
    "dependencia": "por dependência",
    "ordem_parcial": "por ordem parcial",
}


def rotulo_do_modo(modo: str) -> str:
    """Rotulo legível do modo, com o identificador como fallback."""
    return ROTULOS_DO_MODO.get(modo, modo)


def cenario_por_modo(modo: str) -> CenarioCustodia:
    try:
        return CENARIOS[modo]
    except KeyError:
        raise ValueError(
            f"modo de custódia desconhecido: {modo!r} "
            f"(disponíveis: {', '.join(CENARIOS)})"
        ) from None
