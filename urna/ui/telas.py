"""Telas do jogo em texto.

Cada função desenha uma tela completa e não lê entrada: quem lê é o laço em
`app.py`. Essa separação permite testar o conteúdo de cada tela sem sessão
interativa.

Convenções de apresentação, mantidas em todas as telas:

  - o cabeçalho mostra sempre a mesma informação (jogo, seed, mapa, selos);
  - toda tela com escolha lista opções numeradas;
  - `?` mostra as regras, `v` volta, `m` volta ao menu;
  - o feedback usa palavras, nunca apenas cor: uma tela em preto e branco
    continua legível.
"""

from __future__ import annotations

from ..core.config import Config
from ..core.jogo import FASES, Jogo
from ..dados.evidencias import EVIDENCIA_POR_ID
from ..dados.evidencias import ROTULOS_DO_MODO
from ..dados.mapas import MAPAS, nome_da_pista
from . import texto
from .console import Console

LARGURA = texto.LARGURA_PADRAO

# Rotulos do modo de custodia: definidos em `dados`, compartilhados com `core`.
ROTULO_DO_MODO = ROTULOS_DO_MODO


# --------------------------------------------------------------------- comuns


def cabecalho(console: Console, jogo: Jogo, titulo: str = "") -> None:
    """Faixa superior comum a todas as telas."""
    selos = len(jogo.selos)
    marcador = f"selos {selos}/5"
    esquerda = "URNA LÓGICA - Verídia 2042"
    direita = f"seed {jogo.seed} | mapa {jogo.config.mapa} | {marcador}"
    preenche = max(1, LARGURA - len(esquerda) - len(direita))
    console.destaque(esquerda + " " * preenche + direita)
    console.regua()
    if titulo:
        console.titulo(titulo)
        console.branco()


def mensagem(console: Console, resposta) -> None:
    """Mostra o retorno de uma jogada com o tipo e a mensagem."""
    if resposta.tipo == "sucesso":
        console.sucesso(f"[ok] {resposta.mensagem}")
    elif resposta.tipo == "erro":
        console.erro(f"[recusado] {resposta.mensagem}")
    elif resposta.tipo == "aviso":
        console.aviso(f"[atenção] {resposta.mensagem}")
    else:
        console.ok(f"[ok] {resposta.mensagem}")


def rodape_comandos(console: Console, extra: str = "") -> None:
    console.branco()
    console.regua()
    linha = extra or "[?] regras   [v] voltar   [m] menu principal"
    console.fraco(linha)


def _texto_status(status: str) -> str:
    return {"PENDENTE": "pendente", "CONFERIDO": "conferido", "DIVERGENTE": "DIVERGENTE"}.get(
        status, status
    )


# --------------------------------------------------------------------- menu


def menu(console: Console, jogo: Jogo) -> None:
    """Tela inicial: RF01 pede Jogar, Resolver, Instruções, Resultados e Sair."""
    console.branco()
    console.caixa(
        "URNA LÓGICA - O ENIGMA DA ELEIÇÃO DE VERÍDIA",
        [
            "",
            "  Uma falha de sincronização embaralhou os registros da apuração",
            "  de Verídia e interrompeu conexões entre os locais de votação.",
            "",
            "  Você é Analista de Integridade de Dados da Comissão Independente",
            "  de Verificação. Recupere os cinco selos de auditoria e abra o",
            "  Cofre de Verificação.",
            "",
        ],
    )
    console.branco()

    selos = len(jogo.selos)
    console.escrever(f"  Progresso: {selos} de 5 selos  {texto.barra(selos, 5, 20)}")
    console.fraco(
        f"  Seed {jogo.seed} - mapa {jogo.config.mapa} - "
        f"custódia {ROTULO_DO_MODO.get(jogo.config.modo_custodia, jogo.config.modo_custodia)}"
    )
    console.branco()

    console.escrever("  [1] Jogar        modo manual, cinco fases, com feedback")
    console.escrever("  [2] Resolver     modo solver automático (BFS, DFS, DFS recursiva)")
    console.escrever("  [3] Instruções   como jogar, regras de cada fase")
    console.escrever("  [4] Resultados   selos, comparação de algoritmos e métricas")
    console.escrever("  [5] Sair         encerrar o jogo")
    console.branco()

    if jogo.cofre_aberto:
        console.sucesso("  O Cofre de Verificação está aberto: os cinco selos foram recuperados.")
    else:
        console.fraco("  Dica: começar por [1] Jogar. A Fase 1 leva cerca de dois minutos.")
    console.branco()


# --------------------------------------------------------------------- fases


def escolher_fase(console: Console, jogo: Jogo) -> None:
    """Lista as cinco fases com o estado de cada uma."""
    cabecalho(console, jogo, "ESCOLHER FASE")
    for fase in jogo.progresso():
        selo = "selo conquistado" if fase["conquistado"] else (
            "disponível" if fase["desbloqueada"] else "bloqueada"
        )
        console.escrever(f"  [{fase['n']}] Fase {fase['n']} - {fase['nome']}")
        console.fraco(f"      selo: {fase['selo']}  |  situação: {selo}")
    console.branco()
    if jogo.config.liberar_fases:
        console.fraco("  Modo avaliação ativo: todas as fases estão liberadas.")
    else:
        console.fraco("  Cada fase libera a seguinte depois que o selo é conquistado.")
    rodape_comandos(console, "[1]-[5] abrir a fase   [m] menu principal")


def _abertura_de_fase(console: Console, jogo: Jogo, numero: int, objetivo: str) -> None:
    fase = FASES[numero - 1]
    cabecalho(console, jogo, f"FASE {numero} - {fase['nome'].upper()}")
    console.escrever(f"  Selo em disputa: {fase['selo']}")
    console.paragrafo(f"Objetivo: {objetivo}", recuo=2)
    console.branco()


def _sucesso_da_fase(
    console: Console,
    jogo: Jogo,
    numero: int,
    *,
    evidencia=None,
) -> None:
    """Anuncia o selo e, opcionalmente, exibe a evidencia da fase.

    `evidencia` é chamado entre o anúncio e o "[enter] continuar". A Fase 1 usa
    para mostrar a comparação dos três algoritmos na hora: ela é a evidência de
    desempenho que a seção 5.2 do enunciado pede, e antes ficava escondida
    atrás de uma opção que só reaparecia ao reentrar na fase.
    """
    novos = jogo.verificar_selos()
    console.branco()
    if any(f["n"] == numero for f in novos):
        console.sucesso(f"  {FASES[numero - 1]['selo']} conquistado.")
        if numero < 5:
            console.fraco(f"  A Fase {numero + 1} está liberada.")
        else:
            console.sucesso("  O Cofre de Verificação foi aberto. Você concluiu o jogo.")
    else:
        console.ok("  Fase concluída.")

    if evidencia is not None:
        # Contrato: quem fornece `evidencia` cuida do espacamento inicial.
        evidencia()

    console.branco()
    console.fraco("  [enter] continuar")


# ------------------------------------------------------------------ fase 1


def fase1(console: Console, jogo: Jogo, *, selecao: dict) -> None:
    """Tela da Fase 1: o lote embaralhado e os dois seletores."""
    fase = jogo.fase1
    _abertura_de_fase(
        console,
        jogo,
        1,
        "fazer a auditoria aceitar o lote: ordenado por zona, depois seção, "
        "depois horário, sem perder nenhum registro.",
    )

    linhas = []
    for posicao, registro in enumerate(fase.lote, start=1):
        linhas.append(
            [
                str(posicao),
                registro.id,
                registro.zona,
                registro.secao,
                registro.opcao,
                registro.timestamp,
                _texto_status(registro.status),
            ]
        )
    console.escrever(f"  Lote recebido: {len(linhas)} registros, fora de ordem.")
    console.branco()
    console.tabela(
        ["#", "id", "zona", "seção", "opção", "horário", "situação"],
        linhas,
        alinhamentos=["r", "<", "<", "<", "<", "<", "<"],
    )
    console.branco()

    criterio = selecao["criterio"]
    algoritmo = selecao["algoritmo"]
    console.escrever(f"  Critério escolhido : {criterio}")
    console.escrever(f"  Algoritmo escolhido: {algoritmo}")
    console.branco()

    if fase.ultimo:
        console.fraco(
            f"  Última execução: {fase.ultimo['comparacoes']} comparações, "
            f"{fase.ultimo['movimentacoes']} movimentações, "
            f"{fase.ultimo['tempo_ms']:.2f} ms"
        )
        console.branco()

    console.escrever("  [1] Escolher critério de ordenação")
    console.escrever("  [2] Escolher algoritmo")
    console.escrever("  [3] Executar a ordenação e submeter a auditoria")
    if fase.resolvida:
        console.escrever("  [4] Rever a comparação dos três algoritmos")
    else:
        console.escrever("  [4] Comparar os três algoritmos (disponível após o selo)")
    rodape_comandos(console)


def fase1_criterios(console: Console, jogo: Jogo) -> None:
    console.branco()
    console.escrever("  Critérios disponíveis:")
    console.branco()
    for indice, criterio in enumerate(jogo.fase1.criterios_disponiveis(), start=1):
        console.escrever(f"  [{indice}] {criterio['nome']}")
    console.branco()
    console.fraco("  A auditoria aceita apenas um critério. Os outros mostram o porquê da recusa.")


def fase1_algoritmos(console: Console, jogo: Jogo) -> None:
    console.branco()
    console.escrever("  Algoritmos disponíveis:")
    console.branco()
    for indice, algoritmo in enumerate(jogo.fase1.algoritmos_disponiveis(), start=1):
        console.escrever(f"  [{indice}] {algoritmo['nome']:<12} {algoritmo['complexidade']}")


def fase1_comparacao(console: Console, jogo: Jogo) -> None:
    console.branco()
    console.escrever("  Comparação dos três algoritmos sobre o mesmo lote:")
    console.branco()
    linhas = [
        [item["nome"], str(item["comparacoes"]), str(item["movimentacoes"]), item["complexidade"]]
        for item in jogo.fase1.comparar_algoritmos()
    ]
    console.tabela(
        ["algoritmo", "comparações", "movimentações", "complexidade"],
        linhas,
        alinhamentos=["<", "r", "r", "<"],
        recuo=2,
    )
    console.branco()
    console.fraco("  Os três produzem a mesma ordem final: o critério inclui o id como desempate.")


# ------------------------------------------------------------------ fase 2


def fase2(console: Console, jogo: Jogo) -> None:
    """Tela da Fase 2: estruturas, cadeia de dependências e ações."""
    fase = jogo.fase2
    _abertura_de_fase(
        console,
        jogo,
        2,
        "montar a cadeia de custódia na ordem exigida. Cada evidência depende "
        "das anteriores; rascunhos vão para o descarte.",
    )

    descricao = fase.descricao_das_estruturas()
    console.escrever(f"  Fila (FIFO)     : {' '.join(descricao['fila']) or '(vazia)'}")
    console.escrever(f"  Pilha (LIFO)    : {' '.join(descricao['pilha']) or '(vazia)'}  "
                     f"<-- topo à esquerda")
    console.escrever(f"  Custódia        : {' -> '.join(descricao['lista']) or '(vazia)'}")
    console.escrever(f"  Descarte        : {' '.join(descricao['descarte']) or '(vazia)'}")
    console.escrever(f"  Capacidade      : pilha comporta {fase.cenario.capacidade_pilha} evidências")
    console.branco()

    console.escrever("  Cadeia de custódia e dependências:")
    console.branco()
    na_lista = set(fase.custodia)
    presentes = na_lista
    for identificador, exigidos in fase.cenario.requisitos.items():
        dados = EVIDENCIA_POR_ID[identificador]
        if identificador in na_lista:
            situacao = "já está na custódia"
        elif all(e in presentes for e in exigidos):
            situacao = "pode entrar"
        else:
            faltando = [e for e in exigidos if e not in presentes]
            situacao = f"depende de {', '.join(faltando)}"
        console.escrever(f"    {identificador}  {dados['rotulo']:<38} {situacao}")
    for rascunho in sorted(fase.cenario.rascunhos):
        dados = EVIDENCIA_POR_ID[rascunho]
        console.escrever(f"    {rascunho}  {dados['rotulo']:<38} rascunho: vai para o descarte")
    console.branco()

    acoes = fase.acoes_possiveis()
    if not acoes:
        console.escrever("  Nenhuma movimentação possível agora.")
    else:
        console.escrever("  Movimentações possíveis:")
        console.branco()
        for indice, acao in enumerate(acoes, start=1):
            if acao["disponivel"]:
                console.escrever(f"  [{indice}] {acao['rotulo']:<34} move {acao['item']}")
            else:
                console.erro(f"  [{indice}] {acao['rotulo']:<34} move {acao['item']}")
                console.fraco(f"        {acao['motivo']}")
    console.branco()
    console.escrever("  [d] Desfazer a última jogada")
    rodape_comandos(console)


# ------------------------------------------------------------------ fase 3


def fase3(console: Console, jogo: Jogo) -> None:
    """Tela da Fase 3: locais, conexões, energia e pistas."""
    fase = jogo.fase3
    resumo = fase.resumo()
    _abertura_de_fase(
        console,
        jogo,
        3,
        "ir da Central de Auditoria ao Centro de Validação com todas as pistas, "
        "sem violar portas e sem estourar a energia.",
    )

    console.escrever(f"  Local atual : {resumo['nome']}")
    console.escrever(f"  Pistas      : {', '.join(resumo['pistas']) or '(nenhuma)'}")
    console.escrever(f"  Portas      : {', '.join(resumo['portas']) or '(nenhuma liberada)'}")
    console.escrever(f"  Energia     : {resumo['energia']} de {resumo['energia_inicial']}  "
                     f"{texto.barra(resumo['energia'], resumo['energia_inicial'])}")
    console.escrever(f"  Caminho     : {' -> '.join(resumo['caminho'])}")
    explorados = resumo["estados_explorados"]
    console.escrever(
        f"  Explorados  : {explorados} {texto.plural(explorados, 'estado')} (índice AVL)"
    )
    faltam = fase.pistas_faltantes()
    if faltam:
        console.escrever(f"  Faltam      : {', '.join(nome_da_pista(p) for p in faltam)}")
    console.branco()

    console.escrever(f"  Mapa: {fase.cenario.nome}")
    console.paragrafo(fase.cenario.descricao, recuo=2)
    console.branco()

    linhas = []
    for acao in fase.acoes_possiveis():
        # `situacao` e o rotulo curto; `motivo` (completo) fica para o feedback
        # da jogada. Usar o motivo aqui truncava a explicacao na tabela.
        linhas.append([acao["nome"], str(acao["peso"]), acao["situacao"]])
    console.tabela(
        ["local vizinho", "custo", "situação"], linhas,
        alinhamentos=["<", "r", "<"], recuo=2,
    )
    console.branco()

    disponiveis = [a for a in fase.acoes_possiveis() if a["disponivel"]]
    if disponiveis:
        console.escrever("  Para onde ir:")
        console.branco()
        for indice, acao in enumerate(disponiveis, start=1):
            console.escrever(f"  [{indice}] {acao['nome']}")
        console.branco()
    console.escrever("  [d] Desfazer movimento")
    console.escrever("  [a] Pedir uma dica ao solver")
    rodape_comandos(console)


# ------------------------------------------------------------------ fase 4


def fase4(console: Console, jogo: Jogo) -> None:
    """Tela da Fase 4: classificação dos pares e operação da árvore."""
    fase = jogo.fase4
    _abertura_de_fase(
        console,
        jogo,
        4,
        "distinguir estados equivalentes de distintos e operar a árvore AVL "
        "que indexa os estados já visitados.",
    )

    console.escrever("  Tarefas:")
    console.branco()
    for item in fase.progresso():
        marca = "[feito]  " if item["feita"] else "[pendente]"
        console.escrever(f"    {marca} {item['tarefa']}")
    console.branco()

    console.escrever("  Pares de estados:")
    console.branco()
    for indice, par in enumerate(fase.pares(), start=1):
        respondido = par["respondido"]
        if respondido is None:
            situacao = "não classificado"
        else:
            situacao = "equivalentes" if respondido else "distintos"
        console.escrever(f"  [{indice}] {par['titulo']}")
        console.fraco(f"        A: {par['chave_a']}")
        console.fraco(f"        B: {par['chave_b']}")
        console.fraco(f"        situação: {situacao}")
        console.branco()

    resumo = fase.resumo()
    estado_txt = texto.plural(resumo["tamanho"], "estado")
    rotacao_txt = texto.plural(resumo["total_rotacoes"], "rotação", "rotações")
    console.escrever(
        f"  Árvore AVL: {resumo['tamanho']} {estado_txt}, altura {resumo['altura']}, "
        f"{resumo['total_rotacoes']} {rotacao_txt}"
    )
    console.branco()
    if resumo["tamanho"]:
        for linha in fase.desenho().split("\n"):
            console.escrever(f"    {linha}")
        console.branco()

    console.escrever("  [c] Classificar um par (equivalentes ou distintos)")
    console.escrever("  [i] Inserir um estado na árvore")
    console.escrever("  [r] Inserir a sequência que provoca rotação (demonstração)")
    console.escrever("  [t] Tentar inserir uma chave repetida")
    console.escrever("  [b] Buscar uma chave")
    rodape_comandos(console)


def fase4_rotacao(console: Console, jogo: Jogo) -> None:
    console.branco()
    console.escrever("  Árvore antes e depois da última rotação:")
    console.branco()
    for linha in jogo.fase4.desenho_da_ultima_rotacao().split("\n"):
        console.escrever(f"    {linha}")
    console.branco()


# ------------------------------------------------------------------ fase 5


def fase5(console: Console, jogo: Jogo) -> None:
    """Tela da Fase 5: cinco passos e o relatório de seis regras."""
    fase = jogo.fase5
    _abertura_de_fase(
        console,
        jogo,
        5,
        "refazer a auditoria completa, do zero, e emitir um relatório de "
        "consistência com as seis regras satisfeitas.",
    )

    for etapa in fase.etapas():
        marca = "[feito]   " if etapa["concluida"] else "[pendente]"
        console.escrever(f"    {marca} {etapa['rotulo']}")
    console.branco()

    if fase.etapa == 1:
        console.escrever(f"  Arquivo da auditoria: {len(fase.arquivo)} registros em "
                         f"{len(fase.arquivo_por_zona())} zonas.")
        console.branco()
        linhas = [
            [zona, str(len(registros))]
            for zona, registros in fase.arquivo_por_zona().items()
        ]
        console.tabela(["zona", "registros"], linhas, alinhamentos=["<", "r"], recuo=2)
        console.branco()
        console.escrever("  [1] Selecionar o arquivo inteiro")
        console.escrever("  [2] Selecionar uma única zona")

    elif fase.etapa == 2:
        console.escrever(f"  Lote selecionado: {len(fase.lote)} registros.")
        console.branco()
        console.escrever("  [1] Ordenar com Merge Sort")
        console.escrever("  [2] Ordenar com Quick Sort")
        console.escrever("  [3] Ordenar com Bubble Sort")

    elif fase.etapa == 3:
        descricao = fase.triagem.descricao_das_estruturas()
        console.escrever(f"  Fila     : {' '.join(descricao['fila']) or '(vazia)'}")
        console.escrever(f"  Pilha    : {' '.join(descricao['pilha']) or '(vazia)'}")
        console.escrever(f"  Custódia : {' -> '.join(descricao['lista']) or '(vazia)'}")
        console.escrever(f"  Descarte : {' '.join(descricao['descarte']) or '(vazia)'}")
        console.branco()
        acoes = fase.triagem.acoes_possiveis()
        for indice, acao in enumerate(acoes, start=1):
            if acao["disponivel"]:
                console.escrever(f"  [{indice}] {acao['rotulo']} ({acao['item']})")
            else:
                console.erro(f"  [{indice}] {acao['rotulo']} ({acao['item']})")
                console.fraco(f"        {acao['motivo']}")
        console.branco()
        console.escrever("  [d] Desfazer a última jogada")

    elif fase.etapa == 4:
        resumo = fase.trilha.resumo()
        console.escrever(f"  Local atual : {resumo['nome']}")
        console.escrever(f"  Energia     : {resumo['energia']} de {resumo['energia_inicial']}")
        console.escrever(f"  Pistas      : {', '.join(resumo['pistas']) or '(nenhuma)'}")
        console.escrever(f"  Caminho     : {' -> '.join(resumo['caminho'])}")
        console.branco()
        disponiveis = [a for a in fase.trilha.acoes_possiveis() if a["disponivel"]]
        for indice, acao in enumerate(disponiveis, start=1):
            console.escrever(f"  [{indice}] ir para {acao['nome']} (custo {acao['peso']})")
        console.branco()
        console.escrever("  [d] Desfazer movimento")

    elif fase.etapa == 5:
        console.escrever("  Tudo pronto para emitir o relatório de consistência.")
        console.branco()
        console.escrever("  [1] Emitir o relatório")

    else:
        console.escrever("  Relatório já emitido.")

    if fase.relatorio:
        console.branco()
        console.escrever("  Relatório de consistência:")
        console.branco()
        for regra in fase.relatorio["regras"]:
            marca = "ok    " if regra["ok"] else "FALHOU"
            console.escrever(f"    {regra['id']}  {marca}  {regra['descricao']}")
            console.fraco(f"           {regra['detalhe']}")
        console.branco()
        if fase.relatorio["consistente"]:
            console.sucesso("  A trilha de auditoria é reconstruível.")
        else:
            console.erro("  O relatório encontrou inconsistência.")

    console.branco()
    console.escrever("  [r] Deixar o solver concluir esta etapa")
    rodape_comandos(console)


# --------------------------------------------------------------- outras telas


def instrucoes(console: Console, jogo: Jogo) -> None:
    cabecalho(console, jogo, "INSTRUÇÕES E REGRAS")
    console.paragrafo(
        "Você é um Analista de Integridade de Dados da Comissão Independente de "
        "Verificação (CIV). Uma falha de sincronização embaralhou os registros da "
        "apuração de Verídia. Sua tarefa é reconstruir uma trilha de auditoria "
        "consistente, recuperando um selo por fase."
    )
    console.branco()
    console.escrever("  Como jogar, em resumo:")
    console.linhas(
        texto.itens_marcados(
            [
                "Cada tela lista as opções em colchetes: digite o número e [enter].",
                "`?` mostra as regras da fase; `v` volta; `m` volta ao menu principal.",
                "Uma jogada recusada nunca apaga dados: ela explica o motivo e você tenta de novo.",
                "Toda fase pode ser reiniciada sozinha, sem perder os selos já conquistados.",
                "A seed fixa os dados: a mesma seed gera sempre os mesmos registros.",
                "Se a fonte do terminal parecer pequena, aumente: a interface usa 78 colunas.",
            ],
            largura=LARGURA,
            recuo=4,
        )
    )
    console.branco()

    console.escrever("  As cinco fases:")
    console.branco()
    descricoes = [
        ("1", "O Arquivo Embaralhado",
         "ordenar o lote por zona, depois seção, depois horário. Escolha critério e algoritmo."),
        ("2", "A Central de Triagem",
         "montar a cadeia de custódia movendo evidências entre fila, pilha e lista."),
        ("3", "O Mapa das Seções",
         "percorrer o grafo até o Centro de Validação coletando as pistas necessárias."),
        ("4", "O Cofre dos Estados",
         "distinguir estados equivalentes de distintos e operar a árvore AVL."),
        ("5", "A Auditoria Final",
         "refazer a auditoria completa e emitir o relatório de consistência."),
    ]
    for numero, nome, descricao in descricoes:
        console.escrever(f"  Fase {numero} - {nome}")
        console.paragrafo(descricao, recuo=6)
        console.branco()

    console.escrever("  Modo Resolver:")
    console.paragrafo(
        "resolve um desafio automaticamente, com BFS, DFS ou DFS recursiva, e "
        "mostra caminho, custo, estados explorados e a árvore de busca. O solver "
        "usa exatamente as mesmas regras do modo manual.",
        recuo=4,
    )
    console.branco()
    rodape_comandos(console, "[v] voltar ao menu principal")


def resultados(console: Console, jogo: Jogo) -> None:
    cabecalho(console, jogo, "RESULTADOS E MÉTRICAS")
    console.escrever("  Selos recuperados:")
    console.branco()
    for fase in jogo.progresso():
        marca = "conquistado" if fase["conquistado"] else "pendente"
        console.escrever(f"    {fase['n']}  {fase['selo']:<22} {marca}")
    console.branco()

    console.escrever("  Algoritmos de ordenação (sobre o lote da Fase 1):")
    console.branco()
    linhas = [
        [item["nome"], str(item["comparacoes"]), str(item["movimentacoes"]),
         f"{item['tempo_ms']:.2f} ms"]
        for item in jogo.fase1.comparar_algoritmos()
    ]
    console.tabela(["algoritmo", "comparações", "movimentações", "tempo"], linhas,
                   alinhamentos=["<", "r", "r", "r"])
    console.branco()

    console.escrever("  Histórico recente:")
    console.branco()
    for acao in jogo.ultimas_acoes(8):
        console.fraco(f"    {acao}")
    console.branco()

    console.escrever("  Uso de IA:")
    console.paragrafo(
        "Este projeto foi desenvolvido com o auxílio de um assistente de "
        "inteligência artificial. O registro detalhado consta do relatório "
        "técnico.",
        recuo=4,
    )
    console.branco()
    rodape_comandos(console, "[v] voltar ao menu principal")


def resolver_menu(console: Console, jogo: Jogo) -> None:
    cabecalho(console, jogo, "MODO SOLVER")
    console.paragrafo(
        "O solver percorre o espaço de estados com as mesmas regras do modo "
        "manual. Escolha o problema e a estratégia.", recuo=2
    )
    console.branco()
    console.escrever("  Problemas:")
    console.escrever("  [1] Mapa       percorrer o mapa do jogo")
    console.escrever("  [2] Custódia   montar a cadeia de custódia da Fase 2")
    console.branco()
    console.escrever("  Estrategias (escolhidas depois do problema):")
    console.escrever("  [1] BFS - busca em largura, com fila")
    console.escrever("  [2] DFS - busca em profundidade, com pilha")
    console.escrever("  [3] DFS recursiva")
    console.branco()
    console.escrever("  [c] Comparar as três estratégias")
    rodape_comandos(console, "[v] voltar ao menu principal")


def resolver_resultado(console: Console, resultado, cenario_nome: str) -> None:
    """Mostra o resultado de uma execução do solver."""
    console.branco()
    m = resultado.metricas
    if not resultado.encontrado:
        estado = "truncada (limite de estados)" if resultado.truncado else "sem solução"
        console.erro(f"  Busca {m.estrategia}: não encontrou solução ({estado}).")
        console.branco()
        return

    console.ok(
        f"  {m.estrategia}: solução encontrada em "
        f"{m.comprimento_caminho} "
        f"{texto.plural(m.comprimento_caminho, 'movimento')}, "
        f"custo {m.custo}."
    )
    console.escrever(f"  Caminho: {' -> '.join(resultado.acoes)}")
    console.branco()
    console.escrever("  Métricas:")
    console.branco()
    console.tabela(
        ["métrica", "valor"],
        [
            ["estados expandidos", str(m.expandidos)],
            ["estados gerados", str(m.gerados)],
            ["repetidos evitados (AVL)", str(m.repetidos_evitados)],
            ["fronteira máxima (fila/pilha)", str(m.max_fronteira)],
            ["profundidade máxima", str(m.profundidade_max)],
            ["altura da AVL", str(m.altura_avl)],
            ["rotações da AVL", str(m.rotacoes_avl)],
            ["tempo de execução", f"{m.tempo_ms:.3f} ms"],
        ],
        alinhamentos=["<", "r"],
        recuo=2,
    )
    console.branco()


def resolver_comparacao(console: Console, resultados: dict) -> None:
    console.branco()
    console.escrever("  Comparação das estrategias:")
    console.branco()
    linhas = []
    for estrategia, resultado in resultados.items():
        m = resultado.metricas
        linhas.append(
            [
                estrategia,
                str(m.comprimento_caminho),
                str(m.expandidos),
                str(m.repetidos_evitados),
                str(m.max_fronteira),
                str(m.altura_avl),
                f"{m.tempo_ms:.2f}",
            ]
        )
    console.tabela(
        ["estratégia", "caminho", "expandidos", "repetidos", "fronteira", "avl", "ms"],
        linhas,
        alinhamentos=["<", "r", "r", "r", "r", "r", "r"],
        recuo=2,
    )
    console.branco()
    console.fraco(
        "  Compare o comprimento do caminho: só a BFS garante o menor número de movimentos."
    )
    console.fraco("  Compare a fronteira: a DFS explora em profundidade e guarda menos estados.")


def arvore_de_busca(console: Console, resultado, limite: int = 24) -> None:
    from ..core.busca import arvore_para_texto

    console.branco()
    console.escrever("  Árvore de busca (primeiras linhas):")
    console.branco()
    for linha in arvore_para_texto(resultado.arvore, limite=limite).split("\n"):
        console.escrever(f"    {linha}")
    console.branco()


def ajuda_da_fase(console: Console, numero: int) -> None:
    """Regras da fase, consultáveis a qualquer momento com `?`."""
    textos = {
        1: [
            "A auditoria aceita o lote quando ele está ordenado por zona, depois",
            "seção, depois horário. Ordenar por um campo só não basta: há horários",
            "repetidos em zonas diferentes.",
            "",
            "Escolha um algoritmo e execute. Se a ordem estiver errada, o jogo",
            "aponta a primeira posição incorreta.",
        ],
        2: [
            "A fila entrega as evidências na ordem de chegada (E1 primeiro).",
            "A pilha guarda temporariamente, e o último que entra é o primeiro que sai.",
            "A custódia recebe as evidências na ordem exigida pelas dependências.",
            "",
            "Regras:",
            "  - só se move a frente da fila ou o topo da pilha;",
            "  - a pilha comporta no máximo 3 evidências;",
            "  - uma evidência só entra quando as que ela depende já estão lá;",
            "  - rascunhos (E3, E5) vão para o descarte e não entram na custódia;",
            "  - evidência da cadeia não pode ser descartada;",
            "  - [d] desfaz a última jogada.",
        ],
        3: [
            "Cada movimento custa energia igual ao peso da conexão.",
            "Portas bloqueadas exigem uma pista específica: colete-a antes de passar.",
            "Entrar num local com pista coleta a pista automaticamente.",
            "",
            "Você conclui a fase ao chegar ao Centro de Validação com todas as",
            "pistas exigidas. [d] desfaz o último movimento; [a] pede uma dica.",
        ],
        4: [
            "Dois estados na mesma posição NÃO são iguais se diferirem em pistas,",
            "portas ou energia: as ações possíveis mudam.",
            "A ordem em que as pistas foram coletadas, porém, não distingue estados:",
            "a chave canônica ordena as pistas e as portas.",
            "",
            "A árvore AVL guarda os estados visitados pela chave canônica.",
            "Chave repetida é recusada. Cada no mostra altura (h) e fator de",
            "balanceamento (fb).",
        ],
        5: [
            "São cinco passos, nesta ordem: selecionar o lote, ordenar, montar a",
            "custódia, percorrer a trilha e emitir o relatório.",
            "",
            "O relatório avalia seis regras; a trilha só é consistente se todas",
            "passarem. Nada é herdado das fases anteriores: esta auditoria é",
            "refeita do zero.",
        ],
    }
    console.branco()
    console.escrever(f"  Regras da Fase {numero}:")
    console.branco()
    for linha in textos.get(numero, ["Sem regras registradas."]):
        console.escrever(f"    {linha}" if linha else "")
    console.branco()
