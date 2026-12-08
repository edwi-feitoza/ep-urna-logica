"""Mapas ficticios de Verídia.

Cada mapa e um DADO, não código: uma descrição que o `Cenario` interpreta. Um
mapa novo pode ser acrescentado aqui sem alterar nenhuma regra, e o solver
funciona nele imediatamente.

Convenções:

  - `pista`: pista coletada ao ENTRAR no local;
  - `portas`: `{id, guarda, requer}` — a porta `id` bloqueia a entrada no local
    `guarda` e se abre ao coletar a pista `requer`;
  - `requisitos`: pistas que precisam estar coletadas ao chegar ao destino;
  - `arestas`: `[origem, destino]` ou `[origem, destino, peso]`. Sem peso, custa 1.

Requisitos da seção 7.1: o mapa final precisa de pelo menos 8 vertices e 10
conexões, incluindo ao menos uma bifurcação e um caminho alternativo. Os três
mapas abaixo cumprem isso, e os testes verificam.
"""

from __future__ import annotations

PROTOTIPO: dict = {
    "id": "prototipo",
    "nome": "Prototipo (6 locais)",
    "descricao": (
        "Mapa do protótipo sugerido no enunciado: A-B, A-C, B-D, C-D, C-E, D-F, E-F. "
        "Serve para validar as regras antes de aumentar o mapa."
    ),
    "inicio": "A",
    "destino": "F",
    "energia": 8,
    "requisitos": ["AUTH", "SEQ"],
    "vertices": [
        {"id": "A", "nome": "Central de Auditoria"},
        {"id": "B", "nome": "Arquivo Norte"},
        {"id": "C", "nome": "Arquivo Sul"},
        {"id": "D", "nome": "Unidade Leste", "pista": "AUTH"},
        {"id": "E", "nome": "Unidade Oeste", "pista": "SEQ"},
        {"id": "F", "nome": "Centro de Validação"},
    ],
    "arestas": [
        ["A", "B"],
        ["A", "C"],
        ["B", "D"],
        ["C", "D"],
        ["C", "E"],
        ["D", "F"],
        ["E", "F"],
    ],
    "portas": [{"id": "P2", "guarda": "F", "requer": "AUTH"}],
}

OFICIAL: dict = {
    "id": "oficial",
    "nome": "Mapa oficial (9 locais, 13 conexões)",
    "descricao": (
        "Mapa principal do jogo. O atalho A-G-F é o mais curto, mas a porta de G "
        "só abre com a pista de sequência: o caminho mais curto em conexões não é "
        "necessariamente um caminho válido."
    ),
    "inicio": "A",
    "destino": "F",
    "energia": 8,
    "requisitos": ["AUTH", "SEQ"],
    "vertices": [
        {"id": "A", "nome": "Central de Auditoria"},
        {"id": "B", "nome": "Arquivo Norte"},
        {"id": "C", "nome": "Arquivo Sul"},
        {"id": "D", "nome": "Unidade Leste", "pista": "AUTH"},
        {"id": "E", "nome": "Unidade Oeste", "pista": "SEQ"},
        {"id": "F", "nome": "Centro de Validação"},
        {"id": "G", "nome": "Arquivo Oeste"},
        {"id": "H", "nome": "Corredor Técnico"},
        {"id": "I", "nome": "Sala de Contagem"},
    ],
    "arestas": [
        ["A", "B"],
        ["A", "C"],
        ["A", "G"],
        ["B", "D"],
        ["B", "H"],
        ["C", "D"],
        ["C", "E"],
        ["E", "G"],
        ["D", "H"],
        ["D", "F"],
        ["G", "F"],
        ["H", "I"],
        ["I", "F"],
    ],
    "portas": [
        {"id": "P1", "guarda": "G", "requer": "SEQ"},
        {"id": "P2", "guarda": "F", "requer": "AUTH"},
    ],
}

EXTENSO: dict = {
    "id": "extenso",
    "nome": "Mapa extenso (13 locais, 4 pistas)",
    "descricao": (
        "13 locais, 19 conexões, 4 pistas e 3 portas encadeadas: o Laboratorio (K) "
        "só abre com a chave do deposito (J). Serve para comparar BFS e DFS em um "
        "espaço de estados maior."
    ),
    "inicio": "A",
    "destino": "F",
    "energia": 14,
    "requisitos": ["AUTH", "SEQ", "CHAVE", "LACRE"],
    "vertices": [
        {"id": "A", "nome": "Central de Auditoria"},
        {"id": "B", "nome": "Arquivo Norte"},
        {"id": "C", "nome": "Arquivo Sul"},
        {"id": "D", "nome": "Unidade Leste", "pista": "AUTH"},
        {"id": "E", "nome": "Unidade Oeste", "pista": "SEQ"},
        {"id": "F", "nome": "Centro de Validação"},
        {"id": "G", "nome": "Arquivo Oeste"},
        {"id": "H", "nome": "Corredor Técnico"},
        {"id": "I", "nome": "Sala de Contagem"},
        {"id": "J", "nome": "Deposito de Urnas", "pista": "CHAVE"},
        {"id": "K", "nome": "Laboratorio", "pista": "LACRE"},
        {"id": "L", "nome": "Sala de Pericia"},
        {"id": "M", "nome": "Subsolo"},
    ],
    "arestas": [
        ["A", "B"],
        ["A", "C"],
        ["A", "G"],
        ["B", "D"],
        ["B", "H"],
        ["C", "D"],
        ["C", "E"],
        ["E", "G"],
        ["D", "H"],
        ["D", "F"],
        ["G", "F"],
        ["H", "I"],
        ["I", "F"],
        ["I", "J"],
        ["J", "M"],
        ["M", "K"],
        ["H", "L"],
        ["L", "J"],
        ["E", "M"],
    ],
    "portas": [
        {"id": "P1", "guarda": "G", "requer": "SEQ"},
        {"id": "P2", "guarda": "F", "requer": "AUTH"},
        {"id": "P3", "guarda": "K", "requer": "CHAVE"},
    ],
}

# Ordem em que os mapas aparecem no menu: do menor para o maior.
MAPAS: dict[str, dict] = {
    "prototipo": PROTOTIPO,
    "oficial": OFICIAL,
    "extenso": EXTENSO,
}

MAPA_PADRAO = "oficial"

NOMES_DAS_PISTAS: dict[str, str] = {
    "AUTH": "Pista de autenticação",
    "SEQ": "Pista de sequência",
    "CHAVE": "Chave do depósito",
    "LACRE": "Lacre de conferência",
}


def nome_da_pista(codigo: str) -> str:
    """Nome legível da pista, com o código entre parênteses."""
    nome = NOMES_DAS_PISTAS.get(codigo)
    return f"{nome} ({codigo})" if nome else codigo
