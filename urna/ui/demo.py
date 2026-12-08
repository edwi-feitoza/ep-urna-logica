"""Demonstração automática: joga a partida inteira sem entrada do usuário.

Serve a dois propositos: e o roteiro da demonstração em sala (seção 16 do
enunciado) e e uma verificação de fumaca de que o jogo inteiro funciona de ponta
a ponta.

Todas as jogadas passam pelas mesmas classes que o modo manual usa. Não existe
atalho: o que aparece aqui é o que o jogador veria, só que sem esperar pelo
teclado.
"""

from __future__ import annotations

from ..core.busca import buscar
from ..core.cenario import Cenario
from ..core.config import Config
from ..core.jogo import Jogo
from ..dados.mapas import MAPAS
from . import telas
from .console import Console
from .telas import ROTULO_DO_MODO


def _secao(console: Console, titulo: str) -> None:
    linha = "=" * console.largura
    console.branco()
    console.fraco(linha)
    console.titulo(f"  {titulo}")
    console.fraco(linha)


def rodar_demonstracao(config: Config, console: Console) -> int:
    """Executa as cinco fases na ordem e informa o resultado final."""
    jogo = Jogo(config)
    console.branco()
    console.caixa(
        "DEMONSTRAÇÃO AUTOMÁTICA - URNA LÓGICA",
        [
            "",
            f"  seed {config.seed} | mapa {config.mapa} | "
            f"custódia {ROTULO_DO_MODO.get(config.modo_custodia, config.modo_custodia)}",
            "",
            "  Esta demonstração joga as cinco fases sozinha, usando as mesmas",
            "  regras do modo manual. Nenhuma jogada é pré-programada: o solver",
            "  explora o espaço de estados a cada passo.",
            "",
        ],
    )

    # ------------------------------------------------------------ fase 1
    _secao(console, "FASE 1 - O ARQUIVO EMBARALHADO")
    console.paragrafo(
        f"  Lote com {len(jogo.fase1.lote)} registros fora de ordem. "
        "Ordenar por zona, depois seção, depois horário."
    )
    console.branco()
    console.escrever("  Tentativa com critério insuficiente (apenas horário):")
    resposta = jogo.fase1.executar("merge", "timestamp")
    telas.mensagem(console, resposta)
    console.branco()
    console.escrever("  Agora com a chave composta exigida:")
    resposta = jogo.fase1.executar("merge", "composta")
    telas.mensagem(console, resposta)
    console.branco()

    console.escrever("  Comparação dos três algoritmos sobre o mesmo lote:")
    console.branco()
    linhas = [
        [item["nome"], str(item["comparacoes"]), str(item["movimentacoes"]),
         f"{item['tempo_ms']:.2f} ms"]
        for item in jogo.fase1.comparar_algoritmos()
    ]
    console.tabela(["algoritmo", "comparações", "movimentações", "tempo"], linhas,
                   alinhamentos=["<", "r", "r", "r"])
    _selo(console, jogo, 1)

    # ------------------------------------------------------------ fase 2
    _secao(console, "FASE 2 - A CENTRAL DE TRIAGEM")
    console.paragrafo(
        "  O solver monta a cadeia de custódia movendo evidências entre fila, "
        "pilha e lista. As regras são as mesmas do modo manual."
    )
    console.branco()
    resultado = buscar(jogo.fase2.problema(), estrategia="bfs", registrar_arvore=False)
    for acao in resultado.acoes:
        resposta = jogo.fase2.executar(acao)
        console.escrever(f"    {acao:<6} {resposta.mensagem}")
    console.branco()
    console.escrever(f"  Custódia: {' -> '.join(jogo.fase2.custodia)}")
    console.fraco(
        f"  {resultado.metricas.comprimento_caminho} jogadas, "
        f"{resultado.metricas.expandidos} estados expandidos, "
        f"{resultado.metricas.repetidos_evitados} repetidos evitados pela AVL."
    )
    _selo(console, jogo, 2)

    # ------------------------------------------------------------ fase 3
    _secao(console, "FASE 3 - O MAPA DAS SEÇÕES")
    console.paragrafo(
        f"  Mapa: {jogo.fase3.cenario.nome}. "
        "O solver percorre o grafo respeitando portas, pistas e energia."
    )
    console.branco()
    resultado = buscar(jogo.fase3.cenario.problema(), estrategia="bfs", registrar_arvore=False)
    estado = jogo.fase3.cenario.estado_inicial()
    for acao in resultado.acoes:
        resposta = jogo.fase3.mover(acao)
        console.escrever(f"    -> {acao}  {resposta.mensagem}")
        estado = jogo.fase3.estado
    console.branco()
    console.escrever(f"  Caminho: {' -> '.join(jogo.fase3.caminho)}")
    console.escrever(f"  Custo: {jogo.fase3.custo} de {jogo.fase3.cenario.energia_inicial} de energia")
    console.escrever(f"  Pistas coletadas: {', '.join(estado.pistas)}")
    console.fraco(
        f"  {resultado.metricas.expandidos} estados expandidos, "
        f"altura da AVL {resultado.metricas.altura_avl}, "
        f"{resultado.metricas.rotacoes_avl} rotações."
    )
    _selo(console, jogo, 3)

    # ------------------------------------------------------------ fase 4
    _secao(console, "FASE 4 - O COFRE DOS ESTADOS")
    console.escrever("  Classificação dos três pares de estados:")
    console.branco()
    for par in jogo.fase4.pares():
        console.escrever(f"    {par['titulo']}")
        console.fraco(f"      A: {par['chave_a']}")
        console.fraco(f"      B: {par['chave_b']}")
    console.branco()
    for identificador, equivalentes in (("p1", False), ("p2", True), ("p3", False)):
        resposta = jogo.fase4.classificar(identificador, equivalentes)
        console.escrever(f"    {identificador}: {resposta.mensagem}")
    console.branco()

    console.escrever("  Inserindo a sequência que provoca rotação na AVL:")
    resposta = jogo.fase4.inserir_sequencia_de_rotacao()
    console.escrever(f"    {resposta.mensagem}")
    console.branco()
    for linha in jogo.fase4.desenho_da_ultima_rotacao().split("\n"):
        console.escrever(f"    {linha}")
    console.branco()

    console.escrever("  Chave repetida:")
    telas.mensagem(console, jogo.fase4.tentar_duplicata())
    console.branco()
    menor = jogo.fase4.avl.em_ordem()[0]
    console.escrever("  Busca de uma chave existente:")
    telas.mensagem(console, jogo.fase4.buscar(menor))
    console.branco()
    console.escrever("  Busca de uma chave inexistente:")
    telas.mensagem(console, jogo.fase4.buscar("ZZZ|||0"))
    _selo(console, jogo, 4)

    # ------------------------------------------------------------ fase 5
    _secao(console, "FASE 5 - A AUDITORIA FINAL")
    console.paragrafo(
        "  A auditoria final é refeita do zero: arquivo próprio, nova seleção, "
        "nova ordenação, nova custódia e nova trilha."
    )
    console.branco()
    for rotulo, jogada in (
        ("Selecionar o lote", lambda: jogo.fase5.selecionar_lote()),
        ("Ordenar o lote", lambda: jogo.fase5.ordenar_lote("merge")),
        ("Montar a custódia", lambda: jogo.fase5.resolver_custodia()),
        ("Percorrer a trilha", lambda: jogo.fase5.resolver_trilha()),
        ("Emitir o relatório", lambda: jogo.fase5.emitir_relatorio()),
    ):
        console.escrever(f"  {rotulo}:")
        resposta = jogada()
        telas.mensagem(console, resposta)
        console.branco()

    if jogo.fase5.relatorio:
        console.escrever("  Relatório de consistência:")
        console.branco()
        for regra in jogo.fase5.relatorio["regras"]:
            marca = "ok    " if regra["ok"] else "FALHOU"
            console.escrever(f"    {regra['id']}  {marca}  {regra['descricao']}")
            console.fraco(f"           {regra['detalhe']}")
    _selo(console, jogo, 5)

    # ------------------------------------------------------------ final
    _secao(console, "RESULTADO FINAL")
    console.branco()
    for fase in jogo.progresso():
        marca = "selo conquistado" if fase["conquistado"] else "pendente"
        console.escrever(f"  Fase {fase['n']}  {fase['selo']:<24} {marca}")
    console.branco()
    if jogo.cofre_aberto:
        console.sucesso("  O Cofre de Verificação foi aberto. A trilha de auditoria é reconstruível.")
        console.branco()
        console.fraco("  Para jogar manualmente: python3 -m urna")
        return 0

    console.erro("  A demonstração terminou sem abrir o cofre. Verifique as fases pendentes.")
    return 1


def _selo(console: Console, jogo: Jogo, numero: int) -> None:
    """Registra o selo e anuncia."""
    novos = jogo.verificar_selos()
    for fase in novos:
        if fase["n"] == numero:
            console.branco()
            console.sucesso(f"  {fase['selo']} conquistado.")
            return
