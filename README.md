# Urna Lógica — O Enigma da Eleição de Verídia

Exercício Programa da disciplina **Estruturas de Dados e Análise de Algoritmos**
(IPT · Mestrado Profissional em Computação Aplicada).

Jogo de investigação eleitoral fictícia, com **interface de texto**, escrito em
**Python 3.10+ sem dependências externas**. O jogador é um Analista de
Integridade de Dados da Comissão Independente de Verificação (CIV) e precisa
reconstruir uma trilha de auditoria consistente em cinco fases, recuperando um
selo de auditoria por fase até abrir o Cofre de Verificação.

Verídia, seus locais, registros, códigos e opções são **inteiramente fictícios**.
Não há nomes, partidos, números ou resultados de eleições reais. A finalidade é
acadêmica: exercitar lógica, modelagem, estruturas de dados, algoritmos e
auditoria de consistência.

---

## Jogar

Nada precisa ser instalado além do Python 3.10 ou superior.

```bash
python3 -m urna                # jogar
python3 -m urna --demo         # partida completa automática (demonstração)
python3 -m urna --liberar-fases # todas as fases liberadas
```

Menu principal: **Jogar · Resolver · Instruções · Resultados · Sair**.

| Opção | O que faz |
|---|---|
| **Jogar** | as cinco fases, uma por vez, com feedback a cada jogada |
| **Resolver** | o solver resolve mapa ou custódia com BFS, DFS ou DFS recursiva |
| **Instruções** | como jogar e as regras de cada fase |
| **Resultados** | selos, comparação dos algoritmos e histórico |

Em toda tela: `?` mostra as regras da fase, `v` volta, `m` vai ao menu.
Uma jogada recusada nunca apaga dados — ela explica o motivo.

### Para a professora avaliadora

```bash
python3 -m urna --liberar-fases
```

Com `--liberar-fases`, qualquer fase abre direto, sem precisar concluir as
anteriores. A Fase 1 leva cerca de dois minutos.

Se preferir ver o jogo inteiro sem digitar nada:

```bash
python3 -m urna --demo
```

A demonstração joga as cinco fases, mostra a rotação da AVL antes e depois, o
relatório de consistência e abre o cofre. É também o roteiro sugerido para a
apresentação em sala.

## Configuração

Copie `urna.json.exemplo` para `urna.json` na pasta de execução. Todos os campos
são opcionais e podem ser sobrescritos por argumento:

```json
{
  "seed": 2042,
  "mapa": "oficial",
  "modo_custodia": "dependencia",
  "n_registros": 24,
  "liberar_fases": false,
  "max_estados": 200000
}
```

| Campo | Argumento | Efeito |
|---|---|---|
| `seed` | `--seed` | mesma seed ⇒ mesmos registros e mesmo embaralhamento |
| `mapa` | `--mapa` | `prototipo` (fácil), `oficial` (padrão), `extenso` (difícil) |
| `modo_custodia` | `--modo-custodia` | `dependencia` (padrão) ou `ordem_parcial` |
| `liberar_fases` | `--liberar-fases` | libera todas as fases |
| `max_estados` | — | teto de expansão da busca |
| — | `--sem-cor` | desliga as cores (também respeita `NO_COLOR`) |

Chave desconhecida no arquivo é **erro**, não aviso: um erro de digitação na
configuração não pode passar em silêncio.

---

## Estado do projeto

| Etapa | Situação |
|---|---|
| 1. Dados: registros, seed, embaralhamento, critérios | ✅ |
| 2. Ordenação: Bubble, Merge, Quick | ✅ |
| 3. Estruturas: pilha, fila, lista duplamente ligada | ✅ |
| 4. AVL: inserção, busca, rotações, invariantes | ✅ |
| 5. Grafo, estados e busca (BFS/DFS) | ✅ |
| 6. Regras das cinco fases | ✅ |
| 7. Interface de texto, menu e modo solver | ✅ |
| 8. Relatório técnico e registro de IAG | ⏳ pendente |

**562 testes**, nenhuma dependência:

```bash
python3 -m unittest discover -s tests        # 562 testes
python3 -m pytest -q                         # idem, se pytest estiver instalado
```

Documentação:

| Arquivo | Para quem | Conteúdo |
|---|---|---|
| [`docs/guia-do-jogador.md`](docs/guia-do-jogador.md) | quem vai jogar | como executar, como navegar, objetivo e regras de cada fase, solução de cada fase em bloco recolhível |
| [`docs/regras-das-fases.md`](docs/regras-das-fases.md) | quem avalia o projeto | regras formais, decisões de projeto e justificativas |
| [`docs/teste-de-usabilidade.md`](docs/teste-de-usabilidade.md) | quem conduz o teste | protocolo, ficha de observação e registro para o relatório |
| [`docs/uso-de-iag.md`](docs/uso-de-iag.md) | quem avalia a curadoria de IAG | registro das interações com a ferramenta, decisões retidas pelo autor, erros detectados e validação |

## Estrutura

```
urna/
  core/                  # regras e algoritmos: nenhuma dependencia de interface
    rng.py               # gerador mulberry32 com semente
    registros.py         # Registro, RepositorioRegistros, geracao, embaralhar, criterios
    ordenacao.py         # Bubble, Merge e Quick Sort com contagem de comparacoes
    grafo.py             # grafo por lista de adjacencia
    cenario.py           # Estado, Porta e as regras R1-R5 do mapa
    busca.py             # motor generico: BFS, DFS iterativa, DFS recursiva
    config.py            # parametros da partida (JSON + argumentos)
    feedback.py          # Resposta: ok / aviso / erro / sucesso
    jogo.py              # partida: selos, desbloqueio, historico
    fases/fase1..fase5.py
    estruturas/          # pilha, fila, lista ligada, AVL
  dados/
    mapas.py             # os tres mapas de Veridia, como DADOS
    evidencias.py        # evidencias e os dois modos de custodia
  ui/
    texto.py             # formatacao: caixas, tabelas, quebra de linha (puro)
    console.py           # terminal com cor opcional e entrada substituivel
    telas.py             # desenho de cada tela (nao le entrada)
    app.py               # lacos interativos
    demo.py              # partida completa automatica
  __main__.py            # linha de comando
tests/                   # um arquivo de teste por modulo
docs/
  regras-das-fases.md
```

Três separações deliberadas, cada uma com consequência prática:

1. **`core` não conhece a interface.** Todas as regras rodam em teste, sem
   terminal.
2. **`telas.py` desenha, `app.py` lê.** Cada tela é função pura de (estado,
   console), então o conteúdo exibido é verificável por teste.
3. **`dados` são dados.** Um mapa novo, ou o outro modo de custódia, não exigem
   tocar em regra alguma.

## Decisões técnicas

- **Reprodutibilidade.** `rng.py` implementa o mulberry32 com aritmética de 32
  bits mascarada. Os testes comparam a saída com a do algoritmo original em
  JavaScript, então a mesma semente produz a mesma sequência em qualquer máquina.
- **Chave composta da Fase 1.** `(zona, seção, horário)` com o `id_registro` como
  desempate final. O resultado é uma ordem **total**: Bubble, Merge e Quick
  produzem a mesma sequência, mesmo o Quick não sendo estável.
- **Fase 2: dependência, não posição.** Cada evidência declara de quais outras
  depende, e o erro cita a regra violada em vez de revelar o índice esperado. No
  modo padrão isso produz **uma** ordem válida — a sequência do enunciado
  (`E2 → E4 → E1 → E6`) — mas deduzida pelo jogador, não adivinhada. O modo
  `ordem_parcial`, que aceita seis ordens, está implementado e é ativado por
  configuração.
- **Fase 2 exige a pilha.** A fila entrega E1 antes de E2, então é obrigatório
  empilhar E1 para alcançar E2. Há um beco sem saída real (empilhar E6 em vez de
  aceitá-lo) que só se resolve com o desfazer — verificado por busca exaustiva:
  37 estados alcançáveis, 2 sequências de ação até a solução, 6 becos.
- **Lista duplamente ligada.** A custódia cresce pelo fim e o "desfazer" remove o
  último elemento. Com ponteiro para o anterior, `remover_fim` custa O(1); numa
  lista simples custaria O(n).
- **Remoção em estrutura vazia** devolve `None` em vez de levantar exceção, para
  que o feedback seja uma mensagem e não um *traceback* (seção 6.4).
- **Grafo por lista de adjacência**, não dirigido. O mapa é esparso (|E| ~ |V|):
  a lista ocupa O(V+E) contra O(V²) da matriz.
- **Estado** `(posição, pistas, portas, energia)` com chave canônica que **ordena**
  pistas e portas — "coletar AUTH e depois SEQ" é o mesmo estado que o inverso.
- **Motor de busca genérico.** Recebe apenas *estado inicial, chave, objetivo e
  sucessores*. O mesmo código resolve o mapa, a custódia e a Fase 5. Como os
  sucessores saem das mesmas funções que validam a jogada manual, o solver não
  consegue aceitar um caminho que o jogador não poderia percorrer.
- **Estados visitados em AVL.** Consultar e inserir custam O(log n) e um estado
  repetido não é reexpandido.
- **Fase 5 refeita do zero.** A auditoria final gera arquivo próprio e exige nova
  seleção, ordenação, custódia e trilha. Reaproveita módulos e regras, não estado.

## Evidência das decisões

Comparação das três estratégias nos três mapas (saída obtida nesta máquina):

```
cenario       est    caminho  expand  gerados  repet  front  AVL   tempo
prototipo     bfs          5      27       36     25     11    6   0.45ms
prototipo     dfs          7      31       51     17      9    6   0.23ms
oficial       bfs          5      49       69     60     23    7   0.46ms
oficial       dfs          8      45       81     30     14    6   0.31ms
extenso       bfs         11     451      537    730    102   11   6.35ms
extenso       dfs         14     392      884    481     23   10   4.54ms
```

A BFS acha o caminho de menor número de movimentos nos três mapas, e o valor
confere com uma busca em largura escrita independentemente no teste. A DFS chega
por caminhos mais longos mas mantém fronteira menor no mapa extenso (23 contra
102) — o que explica por que ela gasta menos memória e por que não garante
otimalidade.

## Fontes

- Enunciado do EP (PDF fornecido pela professora).
- Rubrica de avaliação por pares da turma (planilha `EDA001`).
