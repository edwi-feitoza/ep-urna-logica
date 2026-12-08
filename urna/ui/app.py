"""Laços interativos do jogo em texto.

`App` liga as telas (em `telas.py`) as fases (em `urna.core.fases`). Toda a
entrada passa por `Console`, o que permite roteirizar uma partida inteira em
teste, sem terminal.

Nenhuma regra de jogo mora aqui: o app lê, despacha e mostra o que a fase
devolveu. Quando uma jogada é recusada, quem explica o motivo é a própria fase.

Robustez que a seção 6.4 e o critério de jogabilidade exigem:

  - entrada inválida nunca derruba o programa: mostra o que era esperado e
    volta a pedir;
  - Ctrl-D e Ctrl-C encerram limpo;
  - toda tela aceita `v` para voltar e `m` para o menu principal.
"""

from __future__ import annotations

from ..core.busca import ESTRATEGIAS, buscar, comparar_estrategias
from ..core.cenario import Cenario
from ..core.jogo import Jogo
from ..dados.mapas import MAPAS
from . import telas
from .console import Console


class App:
    """Aplicação interativa."""

    __slots__ = ("jogo", "console", "_em_execucao")

    def __init__(self, jogo: Jogo, console: Console) -> None:
        self.jogo = jogo
        self.console = console
        self._em_execucao = True

    # ------------------------------------------------------------ utilidades

    def _ler(self, prompt: str = "> ") -> str | None:
        """Lê uma linha. Devolve None quando a entrada termina."""
        valor = self.console.ler(prompt)
        if self.console.eof:
            return None
        return valor.lower()

    def _pausar(self, mensagem: str = "  [enter] continuar") -> bool:
        """Pausa para leitura. Devolve False se a entrada terminou."""
        return self._ler(mensagem) is not None

    def _pedir_estrategia(self) -> str | None:
        """Lê a estrategia. Aceita número ou a inicial (b, d, r)."""
        while True:
            valor = self._ler("  > ")
            if valor is None:
                return None
            por_numero = {"1": "bfs", "2": "dfs", "3": "dfs-rec"}
            por_letra = {"b": "bfs", "d": "dfs", "r": "dfs-rec"}
            if valor in por_numero:
                return por_numero[valor]
            if valor in por_letra:
                return por_letra[valor]
            self.console.erro("  Escolha 1 (BFS), 2 (DFS) ou 3 (DFS recursiva).")

    def _pedir_numero(self, quantidade: int) -> int | None:
        """Lê um número de 1 a `quantidade`. Repete enquanto a entrada for inválida."""
        while True:
            valor = self._ler("  > ")
            if valor is None:
                return None
            if valor.isdigit() and 1 <= int(valor) <= quantidade:
                return int(valor)
            self.console.erro(f"  Digite um número de 1 a {quantidade}.")

    # ------------------------------------------------------------ laco principal

    def executar(self) -> None:
        """Laço principal do menu. Termina com a opção Sair ou com o fim da entrada."""
        while self._em_execucao:
            self.console.branco()
            telas.menu(self.console, self.jogo)
            comando = self._ler("  > ")
            if comando is None:
                break
            if comando in ("1", "jogar"):
                self.jogar()
            elif comando in ("2", "resolver"):
                self.resolver()
            elif comando in ("3", "instrucoes", "instruções"):
                telas.instrucoes(self.console, self.jogo)
                self._pausar()
            elif comando in ("4", "resultados"):
                telas.resultados(self.console, self.jogo)
                self._pausar()
            elif comando in ("5", "sair", "q", "quit"):
                self.console.branco()
                self.console.ok("  Até a próxima investigação.")
                self.console.branco()
                self._em_execucao = False
            else:
                self.console.erro("  Opção inválida. Digite um número de 1 a 5.")

    # ------------------------------------------------------------ jogar

    def jogar(self) -> None:
        """Escolha da fase e despacho."""
        self.console.branco()
        telas.escolher_fase(self.console, self.jogo)
        comando = self._ler("  > ")
        if comando is None:
            return
        if comando in ("m", "menu", "v", ""):
            return
        if comando in ("1", "2", "3", "4", "5"):
            numero = int(comando)
            if not self.jogo.fase_desbloqueada(numero):
                self.console.erro(
                    f"  A Fase {numero} ainda está bloqueada. "
                    f"Conquiste o selo da Fase {numero - 1} primeiro."
                )
                self._pausar()
                return
            self.abrir_fase(numero)
            return
        self.console.erro("  Opção inválida.")

    def abrir_fase(self, numero: int) -> None:
        """Abre a fase indicada, respeitando o bloqueio."""
        if not self.jogo.fase_desbloqueada(numero):
            self.console.erro(f"  A Fase {numero} está bloqueada.")
            return
        destino = {
            1: self.rodar_fase1,
            2: self.rodar_fase2,
            3: self.rodar_fase3,
            4: self.rodar_fase4,
            5: self.rodar_fase5,
        }[numero]
        destino()

    # ------------------------------------------------------------ fase 1

    def rodar_fase1(self) -> None:
        # O padrao NAO pode ser a resposta certa: se fosse, bastaria apertar
        # [3] sem ler nada. `zona` e uma escolha plausivel e incorreta, porque
        # ordenar por um campo so nao satisfaz a auditoria.
        selecao = {
            "criterio": "Zona (apenas)",
            "criterio_id": "zona",
            "algoritmo": "Merge Sort",
            "algoritmo_id": "merge",
        }
        criterios = self.jogo.fase1.criterios_disponiveis()
        algoritmos = self.jogo.fase1.algoritmos_disponiveis()

        while True:
            self.console.branco()
            telas.fase1(self.console, self.jogo, selecao=selecao)
            comando = self._ler("  > ")
            if comando is None or comando in ("v", "m"):
                return
            if comando == "?":
                telas.ajuda_da_fase(self.console, 1)
                self._pausar()
                continue
            if comando == "r":
                self.jogo.reiniciar_fase(1)
                self.console.ok("  Fase 1 reiniciada.")
                self._pausar()
                continue

            if comando == "1":
                telas.fase1_criterios(self.console, self.jogo)
                escolha = self._pedir_numero(len(criterios))
                if escolha is None:
                    return
                selecao["criterio_id"] = criterios[escolha - 1]["id"]
                selecao["criterio"] = criterios[escolha - 1]["nome"]
                continue

            if comando == "2":
                telas.fase1_algoritmos(self.console, self.jogo)
                escolha = self._pedir_numero(len(algoritmos))
                if escolha is None:
                    return
                selecao["algoritmo_id"] = algoritmos[escolha - 1]["id"]
                selecao["algoritmo"] = algoritmos[escolha - 1]["nome"]
                continue

            if comando == "3":
                resposta = self.jogo.fase1.executar(
                    selecao["algoritmo_id"], selecao["criterio_id"]
                )
                self.console.branco()
                telas.mensagem(self.console, resposta)
                if resposta.ok:
                    # A comparação é a evidência de desempenho da fase; exibi-la
                    # aqui evita que fique escondida ao voltar para o menu.
                    telas._sucesso_da_fase(
                        self.console,
                        self.jogo,
                        1,
                        evidencia=lambda: telas.fase1_comparacao(self.console, self.jogo),
                    )
                    self._pausar()
                    return
                self._pausar()
                continue

            if comando == "4":
                if not self.jogo.fase1.resolvida:
                    self.console.erro(
                        "  A comparação fica disponível depois que o lote for aceito."
                    )
                else:
                    telas.fase1_comparacao(self.console, self.jogo)
                self._pausar()
                continue

            self.console.erro("  Opção inválida. Use 1, 2, 3, 4, ? ou v.")

    # ------------------------------------------------------------ fase 2

    def rodar_fase2(self) -> None:
        while True:
            self.console.branco()
            telas.fase2(self.console, self.jogo)
            acoes = self.jogo.fase2.acoes_possiveis()
            comando = self._ler("  > ")
            if comando is None or comando in ("v", "m"):
                return
            if comando == "?":
                telas.ajuda_da_fase(self.console, 2)
                self._pausar()
                continue
            if comando == "r":
                self.jogo.reiniciar_fase(2)
                self.console.ok("  Fase 2 reiniciada.")
                self._pausar()
                continue
            if comando == "d":
                resposta = self.jogo.fase2.desfazer()
                self.console.branco()
                telas.mensagem(self.console, resposta)
                self._pausar()
                continue

            if comando.isdigit() and 1 <= int(comando) <= len(acoes):
                acao = acoes[int(comando) - 1]["codigo"]
                resposta = self.jogo.fase2.executar(acao)
                self.console.branco()
                telas.mensagem(self.console, resposta)
                if resposta.ok and self.jogo.fase2.concluida():
                    telas._sucesso_da_fase(self.console, self.jogo, 2)
                    self._pausar()
                    return
                self._pausar()
                continue

            self.console.erro("  Opção inválida. Use o número da movimentação, d, ? ou v.")

    # ------------------------------------------------------------ fase 3

    def rodar_fase3(self) -> None:
        while True:
            self.console.branco()
            telas.fase3(self.console, self.jogo)
            disponiveis = [
                a for a in self.jogo.fase3.acoes_possiveis() if a["disponivel"]
            ]
            comando = self._ler("  > ")
            if comando is None or comando in ("v", "m"):
                return
            if comando == "?":
                telas.ajuda_da_fase(self.console, 3)
                self._pausar()
                continue
            if comando == "r":
                self.jogo.reiniciar_fase(3)
                self.console.ok("  Fase 3 reiniciada.")
                self._pausar()
                continue
            if comando == "d":
                resposta = self.jogo.fase3.desfazer()
                self.console.branco()
                telas.mensagem(self.console, resposta)
                self._pausar()
                continue
            if comando == "a":
                resposta = self.jogo.fase3.dica()
                self.console.branco()
                telas.mensagem(self.console, resposta)
                self._pausar()
                continue

            if comando.isdigit() and 1 <= int(comando) <= len(disponiveis):
                destino = disponiveis[int(comando) - 1]["destino"]
                resposta = self.jogo.fase3.mover(destino)
                self.console.branco()
                telas.mensagem(self.console, resposta)
                if resposta.ok and self.jogo.fase3.concluida:
                    telas._sucesso_da_fase(self.console, self.jogo, 3)
                    self._pausar()
                    return
                self._pausar()
                continue

            self.console.erro("  Opção inválida. Use o número do local, d, a, ? ou v.")

    # ------------------------------------------------------------ fase 4

    def rodar_fase4(self) -> None:
        while True:
            self.console.branco()
            telas.fase4(self.console, self.jogo)
            comando = self._ler("  > ")
            if comando is None or comando in ("v", "m"):
                return
            if comando == "?":
                telas.ajuda_da_fase(self.console, 4)
                self._pausar()
                continue
            if comando == "r":
                self.console.branco()
                telas.mensagem(self.console, self.jogo.fase4.inserir_sequencia_de_rotacao())
                telas.fase4_rotacao(self.console, self.jogo)
                self._verificar_fim_da_fase4()
                self._pausar()
                continue

            if comando == "c":
                pares = self.jogo.fase4.pares()
                self.console.branco()
                self.console.escrever("  Qual par classificar?")
                self.console.branco()
                for indice, par in enumerate(pares, start=1):
                    self.console.escrever(f"  [{indice}] {par['titulo']}")
                escolha = self._pedir_numero(len(pares))
                if escolha is None:
                    return
                self.console.branco()
                self.console.escrever("  Eles são equivalentes?")
                self.console.escrever("  [1] Sim, equivalentes (mesma chave canônica)")
                self.console.escrever("  [2] Não, distintos (chaves diferentes)")
                opcao = self._pedir_numero(2)
                if opcao is None:
                    return
                resposta = self.jogo.fase4.classificar(
                    pares[escolha - 1]["id"], opcao == 1
                )
                self.console.branco()
                telas.mensagem(self.console, resposta)
                self._verificar_fim_da_fase4()
                self._pausar()
                continue

            if comando == "i":
                self.console.branco()
                self.console.escrever(
                    "  Informe o estado no formato: posição[,pistas][,energia]"
                )
                self.console.fraco("    exemplo: D,AUTH,5   ou   C,,7")
                entrada = self._ler("  > ")
                if entrada is None:
                    return
                partes = [p.strip() for p in entrada.split(",")]
                posicao = partes[0] if partes else ""
                if not posicao:
                    self.console.erro("  Informe pelo menos a posição.")
                    self._pausar()
                    continue
                pistas = [p for p in partes[1:-1] if p] if len(partes) > 2 else (
                    [partes[1]] if len(partes) == 2 and partes[1] else []
                )
                energia = 5
                if len(partes) >= 2 and partes[-1].isdigit():
                    energia = int(partes[-1])
                try:
                    resposta = self.jogo.fase4.inserir(posicao, pistas, energia)
                except ValueError as erro:
                    self.console.erro(f"  Estado inválido: {erro}")
                    self._pausar()
                    continue
                self.console.branco()
                telas.mensagem(self.console, resposta)
                self._verificar_fim_da_fase4()
                self._pausar()
                continue

            if comando == "t":
                self.console.branco()
                telas.mensagem(self.console, self.jogo.fase4.tentar_duplicata())
                self._verificar_fim_da_fase4()
                self._pausar()
                continue

            if comando == "b":
                if self.jogo.fase4.avl.tamanho == 0:
                    self.console.erro("  A árvore está vazia: insira estados antes de buscar.")
                    self._pausar()
                    continue
                self.console.branco()
                self.console.escrever("  Chave a buscar (enter para a menor chave da árvore):")
                entrada = self._ler("  > ")
                if entrada is None:
                    return
                chave = entrada or self.jogo.fase4.avl.em_ordem()[0]
                self.console.branco()
                telas.mensagem(self.console, self.jogo.fase4.buscar(chave))
                self._verificar_fim_da_fase4()
                self._pausar()
                continue

            self.console.erro("  Opção inválida. Use c, i, r, t, b, ? ou v.")

    def _verificar_fim_da_fase4(self) -> None:
        if self.jogo.fase4.resolvida:
            telas._sucesso_da_fase(self.console, self.jogo, 4)

    # ------------------------------------------------------------ fase 5

    def rodar_fase5(self) -> None:
        while True:
            self.console.branco()
            telas.fase5(self.console, self.jogo)
            fase = self.jogo.fase5
            comando = self._ler("  > ")
            if comando is None or comando in ("v", "m"):
                return
            if comando == "?":
                telas.ajuda_da_fase(self.console, 5)
                self._pausar()
                continue
            if comando == "r":
                self.console.branco()
                self._passo_automatico_da_fase5()
                self._pausar()
                continue

            if fase.etapa == 1 and comando == "1":
                self.console.branco()
                telas.mensagem(self.console, fase.selecionar_lote())
                self._pausar()
                continue
            if fase.etapa == 1 and comando == "2":
                zonas = list(fase.arquivo_por_zona())
                self.console.branco()
                self.console.escrever("  Qual zona?")
                self.console.branco()
                for indice, zona in enumerate(zonas, start=1):
                    self.console.escrever(f"  [{indice}] zona {zona}")
                escolha = self._pedir_numero(len(zonas))
                if escolha is None:
                    return
                self.console.branco()
                telas.mensagem(self.console, fase.selecionar_lote([zonas[escolha - 1]]))
                self._pausar()
                continue
            if fase.etapa == 2 and comando in ("1", "2", "3"):
                algoritmo = {"1": "merge", "2": "quick", "3": "bubble"}[comando]
                self.console.branco()
                telas.mensagem(self.console, fase.ordenar_lote(algoritmo))
                self._pausar()
                continue
            if fase.etapa == 3:
                if comando == "d":
                    self.console.branco()
                    telas.mensagem(self.console, fase.triagem.desfazer())
                    self._pausar()
                    continue
                acoes = fase.triagem.acoes_possiveis()
                if comando.isdigit() and 1 <= int(comando) <= len(acoes):
                    self.console.branco()
                    telas.mensagem(self.console, fase.jogar_custodia(acoes[int(comando) - 1]["codigo"]))
                    self._pausar()
                    continue
            if fase.etapa == 4:
                if comando == "d":
                    self.console.branco()
                    telas.mensagem(self.console, fase.trilha.desfazer())
                    self._pausar()
                    continue
                disponiveis = [a for a in fase.trilha.acoes_possiveis() if a["disponivel"]]
                if comando.isdigit() and 1 <= int(comando) <= len(disponiveis):
                    destino = disponiveis[int(comando) - 1]["destino"]
                    self.console.branco()
                    telas.mensagem(self.console, fase.mover_na_trilha(destino))
                    self._pausar()
                    continue
            if fase.etapa == 5 and comando == "1":
                self.console.branco()
                resposta = fase.emitir_relatorio()
                telas.mensagem(self.console, resposta)
                if resposta.ok:
                    telas._sucesso_da_fase(self.console, self.jogo, 5)
                self._pausar()
                continue

            self.console.erro("  Opção inválida para esta etapa.")

    def _passo_automatico_da_fase5(self) -> None:
        """Avança uma etapa da Fase 5 usando o solver, com as mesmas regras."""
        fase = self.jogo.fase5
        if fase.etapa == 1:
            telas.mensagem(self.console, fase.selecionar_lote())
        elif fase.etapa == 2:
            telas.mensagem(self.console, fase.ordenar_lote())
        elif fase.etapa == 3:
            telas.mensagem(self.console, fase.resolver_custodia())
        elif fase.etapa == 4:
            telas.mensagem(self.console, fase.resolver_trilha())
        elif fase.etapa == 5:
            resposta = fase.emitir_relatorio()
            telas.mensagem(self.console, resposta)
            if resposta.ok:
                telas._sucesso_da_fase(self.console, self.jogo, 5)
        else:
            self.console.fraco("  A Fase 5 já está concluída.")

    # ------------------------------------------------------------ resolver

    def resolver(self) -> None:
        """Modo solver: escolhe problema e estrategia e mostra as métricas."""
        while True:
            self.console.branco()
            telas.resolver_menu(self.console, self.jogo)
            comando = self._ler("  > ")
            if comando is None or comando in ("v", "m"):
                return

            if comando in ("1", "2"):
                problema_nome = "mapa" if comando == "1" else "custodia"
                self.console.branco()
                self.console.escrever(f"  Problema: {problema_nome}. Escolha a estrategia.")
                self.console.branco()
                if problema_nome == "mapa":
                    nomes = lista_de_mapas()
                    self.console.escrever("  Mapa:")
                    for indice, (chave, rotulo) in enumerate(nomes, start=1):
                        padrao = "  (padrão)" if chave == self.jogo.config.mapa else ""
                        self.console.escrever(f"  [{indice}] {rotulo}{padrao}")
                    self.console.branco()
                    escolha_mapa = self._pedir_numero(len(nomes))
                    if escolha_mapa is None:
                        return
                    cenario = Cenario(MAPAS[nomes[escolha_mapa - 1][0]])
                    problema = cenario.problema()
                    rotulo_problema = cenario.nome
                else:
                    problema = self.jogo.fase2.problema()
                    rotulo_problema = "Custódia da Fase 2"

                self.console.branco()
                self.console.escrever("  [1] BFS   [2] DFS   [3] DFS recursiva")
                estrategia = self._pedir_estrategia()
                if estrategia is None:
                    return

                resultado = buscar(
                    problema,
                    estrategia=estrategia,
                    max_estados=self.jogo.config.max_estados,
                )
                self.console.branco()
                self.console.titulo(f"  {rotulo_problema} - {ESTRATEGIAS[estrategia]}")
                telas.resolver_resultado(self.console, resultado, rotulo_problema)
                if resultado.encontrado and resultado.arvore:
                    self.console.escrever("  Ver a árvore de busca? (s/n)")
                    if (self._ler("  > ") or "n").startswith("s"):
                        telas.arvore_de_busca(self.console, resultado)
                self._pausar()
                continue

            if comando == "c":
                self.console.branco()
                self.console.escrever("  Comparar em qual problema?")
                self.console.escrever("  [1] Mapa    [2] Custódia")
                escolha = self._pedir_numero(2)
                if escolha is None:
                    return
                if escolha == 1:
                    problema = Cenario(MAPAS[self.jogo.config.mapa]).problema()
                    rotulo = f"Mapa {self.jogo.config.mapa}"
                else:
                    problema = self.jogo.fase2.problema()
                    rotulo = "Custodia"
                resultados = comparar_estrategias(
                    problema, max_estados=self.jogo.config.max_estados
                )
                self.console.branco()
                self.console.titulo(f"  {rotulo} - comparação")
                telas.resolver_comparacao(self.console, resultados)
                self._pausar()
                continue

            self.console.erro("  Opção inválida. Use 1, 2, c ou v.")


def lista_de_mapas() -> list[tuple[str, str]]:
    """Mapas disponíveis como pares (chave, rotulo)."""
    return [(chave, definicao["nome"]) for chave, definicao in MAPAS.items()]
