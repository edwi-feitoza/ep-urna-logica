"""Registros de votação ficticios, repositorio em vetor e critérios de ordenação.

Este modulo cobre a Fase 1 na parte de dados: a estrutura `Registro`, o vetor de
acesso indexado que recusa identificadores repetidos, o gerador reproduzível e o
embaralhamento por semente.

Os campos obrigatórios seguem a tabela 5.1 do enunciado: id_registro, zona,
seção, opção, timestamp e status. Nenhum campo foi acrescentado.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable, Iterable, Sequence

from .rng import criar_rng

STATUS_VALIDOS = ("PENDENTE", "CONFERIDO", "DIVERGENTE")

# Opcoes 100% ficticias. Nenhuma relacao com partidos, candidatos ou numeros
# reais, conforme a secao "IMPORTANTE" do enunciado.
OPCOES: dict[str, str] = {
    "11": "Lista Aurora",
    "22": "Lista Cedro",
    "33": "Lista Mare",
    "44": "Lista Prisma",
    "00": "Voto em branco",
}

_RE_ID = re.compile(r"^VR-\d{4,}$")
_RE_ZONA = re.compile(r"^\d{2}$")
_RE_SECAO = re.compile(r"^\d{3}$")
_RE_OPCAO = re.compile(r"^\d{2}$")
_RE_TIMESTAMP = re.compile(r"^([01]\d|2[0-3]):[0-5]\d:[0-5]\d$")


@dataclass(frozen=True, slots=True)
class Registro:
    """Um registro de votação ficticio, imutável e validado na construção."""

    id: str
    zona: str
    secao: str
    opcao: str
    timestamp: str
    status: str = "PENDENTE"

    def __post_init__(self) -> None:
        # Normaliza os codigos numericos antes de validar, para que `3` e `03`
        # representem a mesma zona. `object.__setattr__` e necessario porque a
        # dataclass e congelada.
        object.__setattr__(self, "id", str(self.id))
        object.__setattr__(self, "zona", f"{int(self.zona):02d}")
        object.__setattr__(self, "secao", f"{int(self.secao):03d}")
        object.__setattr__(self, "opcao", f"{int(self.opcao):02d}")
        object.__setattr__(self, "timestamp", str(self.timestamp))
        object.__setattr__(self, "status", str(self.status))

        if not _RE_ID.match(self.id):
            raise ValueError(f"id_registro inválido: {self.id!r} (esperado VR-0001)")
        if not _RE_ZONA.match(self.zona):
            raise ValueError(f"zona inválida: {self.zona!r} (esperado 2 digitos)")
        if not _RE_SECAO.match(self.secao):
            raise ValueError(f"seção inválida: {self.secao!r} (esperado 3 digitos)")
        if not _RE_OPCAO.match(self.opcao):
            raise ValueError(f"opção inválida: {self.opcao!r} (esperado 2 digitos)")
        if not _RE_TIMESTAMP.match(self.timestamp):
            raise ValueError(f"timestamp inválido: {self.timestamp!r} (esperado HH:MM:SS)")
        if self.status not in STATUS_VALIDOS:
            raise ValueError(
                f"status inválido: {self.status!r} (esperado um de {', '.join(STATUS_VALIDOS)})"
            )

    @property
    def opcao_nome(self) -> str:
        """Nome ficticio da opção, quando o código existir na tabela."""
        return OPCOES.get(self.opcao, "código desconhecido")

    def descricao(self) -> str:
        """Descrição curta usada nas mensagens de feedback do jogo."""
        return (
            f"{self.id} (zona {self.zona}, seção {self.secao}, "
            f"hora {self.timestamp}, {self.status})"
        )


class RepositorioRegistros:
    """Vetor de registros com acesso indexado e controle de identificadores.

    O vetor (`list`) e o armazenamento; o conjunto de ids existe apenas para
    recusar duplicatas em tempo constante. A ordem de inserção e preservada.
    """

    __slots__ = ("_itens", "_ids", "rejeitados")

    def __init__(self) -> None:
        self._itens: list[Registro] = []
        self._ids: set[str] = set()
        self.rejeitados: list[dict] = []

    def __len__(self) -> int:
        return len(self._itens)

    def __iter__(self):
        return iter(self._itens)

    @property
    def tamanho(self) -> int:
        return len(self._itens)

    def adicionar(self, registro: Registro) -> bool:
        """Adiciona um registro. Devolve False (sem alterar nada) se o id repetir."""
        if not isinstance(registro, Registro):
            raise TypeError("esperado um objeto Registro")
        if registro.id in self._ids:
            return False
        self._ids.add(registro.id)
        self._itens.append(registro)
        return True

    def obter(self, indice: int) -> Registro:
        return self._itens[indice]

    def para_lista(self) -> list[Registro]:
        """Cópia do vetor interno, para não expor o estado mutável."""
        return list(self._itens)

    def buscar_por_id(self, id_registro: str) -> Registro | None:
        for registro in self._itens:
            if registro.id == id_registro:
                return registro
        return None

    @classmethod
    def carregar(cls, brutos: Iterable[dict]) -> tuple["RepositorioRegistros", list[dict]]:
        """Carrega objetos simples (ex.: JSON).

        Registros inválidos e duplicados não interrompem a carga: são devolvidos
        na lista de rejeitados com o motivo, para que a interface possa explica-los.
        """
        repo = cls()
        for bruto in brutos:
            try:
                registro = Registro(**bruto)
            except (TypeError, ValueError) as erro:
                repo.rejeitados.append({"bruto": bruto, "erro": str(erro)})
                continue
            if not repo.adicionar(registro):
                repo.rejeitados.append(
                    {"bruto": bruto, "erro": f"identificador repetido: {registro.id}"}
                )
        return repo, repo.rejeitados


def gerar_registros(
    n: int,
    semente: int,
    *,
    zonas: int = 6,
    secoes_por_zona: int = 12,
) -> list[Registro]:
    """Gera `n` registros ficticios de forma deterministica.

    Os horários vem de um conjunto pequeno de proposito: assim existem registros
    com o MESMO horário em zonas diferentes, que e justamente o que torna
    insuficiente ordenar apenas por horário (enigma 5.3).
    """
    if n < 0:
        raise ValueError("n não pode ser negativo")
    if zonas < 1 or secoes_por_zona < 1:
        raise ValueError("zonas e seções_por_zona precisam ser >= 1")

    rng = criar_rng(semente)
    codigos = list(OPCOES)
    minutos = (0, 15, 30, 45)
    segundos = (0, 30)
    registros: list[Registro] = []

    for i in range(n):
        sorteio = rng()
        if sorteio < 0.08:
            status = "DIVERGENTE"
        elif sorteio < 0.40:
            status = "CONFERIDO"
        else:
            status = "PENDENTE"
        registros.append(
            Registro(
                id=f"VR-{i + 1:04d}",
                zona=f"{rng.inteiro(1, zonas):02d}",
                secao=f"{rng.inteiro(1, secoes_por_zona):03d}",
                opcao=rng.escolher(codigos),
                timestamp=(
                    f"{rng.inteiro(8, 17):02d}:"
                    f"{rng.escolher(minutos):02d}:"
                    f"{rng.escolher(segundos):02d}"
                ),
                status=status,
            )
        )
    return registros


def embaralhar(registros: Sequence[Registro], semente: int) -> list[Registro]:
    """Embaralhamento Fisher-Yates reproduzível. Devolve uma cópia."""
    rng = criar_rng(semente)
    copia = list(registros)
    for i in range(len(copia) - 1, 0, -1):
        j = int(rng() * (i + 1))
        copia[i], copia[j] = copia[j], copia[i]
    return copia


# ---------------------------------------------------------------- criterios


@dataclass(frozen=True, slots=True)
class Criterio:
    """Um critério de ordenação: nome legível e função que extrai a chave.

    A chave e uma tupla. Comparar tuplas em Python compara campo a campo, na
    ordem, o que e exatamente a definição de chave composta pedida no enigma
    5.3.

    O `id_registro` entra como último componente de TODOS os critérios. Isso
    torna a ordem total: dois registros nunca empatam, então Bubble, Merge e
    Quick Sort produzem a mesma sequência final, mesmo o Quick não sendo estável.
    """

    id: str
    nome: str
    chave: Callable[[Registro], tuple]

    def comparar(self, a: Registro, b: Registro) -> int:
        """Comparador de três vias: negativo se a < b, zero se iguais, positivo se a > b."""
        ka, kb = self.chave(a), self.chave(b)
        return (ka > kb) - (ka < kb)


CRITERIOS: dict[str, Criterio] = {
    "id": Criterio("id", "Identificador", lambda r: (r.id,)),
    "zona": Criterio("zona", "Zona (apenas)", lambda r: (int(r.zona), r.id)),
    "secao": Criterio("secao", "Seção (apenas)", lambda r: (int(r.secao), r.id)),
    "opcao": Criterio("opcao", "Opção (apenas)", lambda r: (int(r.opcao), r.id)),
    "timestamp": Criterio("timestamp", "Horário (apenas)", lambda r: (r.timestamp, r.id)),
    "composta": Criterio(
        "composta",
        "Zona -> Seção -> Horário (chave composta)",
        lambda r: (int(r.zona), int(r.secao), r.timestamp, r.id),
    ),
}

CRITERIO_AUDITORIA = CRITERIOS["composta"]


# ---------------------------------------------------------------- verificacao


@dataclass(frozen=True, slots=True)
class FalhaOrdem:
    """Primeiro ponto em que a ordem exigida deixa de valer."""

    indice: int
    anterior: Registro
    atual: Registro

    @property
    def posicao(self) -> int:
        """Posição 1-based, como o jogador ve na tela."""
        return self.indice + 1


def verificar_ordem(registros: Sequence[Registro], criterio: Criterio) -> FalhaOrdem | None:
    """Devolve None se o vetor esta ordenado, ou a primeira violação encontrada."""
    for i in range(1, len(registros)):
        if criterio.comparar(registros[i - 1], registros[i]) > 0:
            return FalhaOrdem(i, registros[i - 1], registros[i])
    return None


def mesmo_conjunto(a: Sequence[Registro], b: Sequence[Registro]) -> bool:
    """Verifica se `b` e permutação de `a`: nenhum registro perdido ou duplicado."""
    if len(a) != len(b):
        return False
    contagem: dict[str, int] = {}
    for registro in a:
        contagem[registro.id] = contagem.get(registro.id, 0) + 1
    for registro in b:
        atual = contagem.get(registro.id, 0)
        if atual == 0:
            return False
        contagem[registro.id] = atual - 1
    return all(valor == 0 for valor in contagem.values())
