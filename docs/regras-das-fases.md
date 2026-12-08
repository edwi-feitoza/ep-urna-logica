# Regras das cinco fases — proposta para revisão

Documento de projeto. **Nada aqui está codificado ainda.** O objetivo é fechar as
regras antes de escrever, como o enunciado recomenda na seção 13, etapa 2:
"escrevam as regras como condições verificáveis: o que permite uma jogada, o que
bloqueia uma porta, como se ganha um selo e quando o jogo termina. Evitem regras
vagas."

Cada regra abaixo está escrita como função que recebe **(estrutura ou estado,
elemento ou ação)** e devolve **válido/inválido com motivo**. É o formato que a
seção 6.3 exige.

---

## 0. Regras transversais (valem nas cinco fases)

| Regra | Enunciado |
|---|---|
| T1 | Cada fase tem **objetivo verificável**, regras consultáveis na tela e **condição de sucesso** explícita. |
| T2 | Toda jogada inválida devolve **motivo em português** e **não altera nenhum estado** (seção 6.4). |
| T3 | **Reiniciar fase** reinicia só a fase atual; os selos já conquistados são mantidos. |
| T4 | **Desfazer** reverte a última jogada válida, usando a pilha de histórico. |
| T5 | Toda aleatoriedade deriva da **seed** da partida. Mesma seed, mesmos dados. |
| T6 | O selo da fase *n* desbloqueia a fase *n+1*. Um **modo avaliação** libera todas as fases para quem quer demonstrar sem jogar as anteriores. |
| T7 | O jogo termina de verdade no **Cofre de Verificação**, quando os cinco selos estão obtidos. |

---

## 1. Fase 1 — O Arquivo Embaralhado

**Selo:** da Ordem.

**Objetivo verificável.** A auditoria aceita o lote quando ele está ordenado por
**zona → seção → horário** e nenhum registro foi perdido ou duplicado.

**Estado inicial.** `Registro[]` embaralhado pela seed, exibido em tabela.

**Ações.** Escolher o critério (`id`, `zona`, `secao`, `opcao`, `timestamp`,
`composta`), escolher o algoritmo (`bubble`, `merge`, `quick`) e executar.

**Regras**

- **F1.1** Critério de um só campo é **recusado**: a auditoria exige a chave
  composta. O motivo mostra por que — há horários repetidos em zonas diferentes.
- **F1.2** A ordenação nunca destrói dados: toda tentativa parte do lote
  embaralhado original.
- **F1.3** A verificação confere duas coisas independentes: se o vetor está na
  ordem exigida (apontando a **primeira posição incorreta**) e se o conjunto de
  registros é o mesmo de entrada.

**Sucesso.** Critério `composta` + qualquer algoritmo + ordem válida + conjunto
íntegro.

**Feedback ao errar.** "A auditoria recusou o lote. Primeiro ponto incorreto:
posição 7 — VR-0031 (zona 02…) aparece depois de VR-0044 (zona 03…), mas deveria
vir antes."

**Depois do selo.** A tela libera a comparação dos três algoritmos sobre o mesmo
lote (comparações, movimentações e tempo), que é a evidência exigida na seção 5.2.

---

## 2. Fase 2 — A Central de Triagem

**Selo:** da Custódia.

### 2.1 O problema da versão original

A forma mais direta — guardar a sequência-alvo `E2 → E4 → E1 → E6` no cenário e
comparar `item.id` com `alvo[posição]` — cumpre o enunciado ao pé da letra, mas
degrada a experiência: a mensagem de erro revela a posição esperada ("a posição 2
da custódia exige E4"), então o jogador resolve por tentativa e erro, sem deduzir
nada. O próprio enunciado pede que o enigma "não seja resolvido por uma sequência
fixa escondida no código" (6.3).

### 2.2 A regra proposta: dependência, não posição

Cada evidência declara **de quais outras depende** para entrar na custódia. A
cadeia é montada seguindo essas dependências, que o jogador lê na tela.

| Evidência | O que é | Depende de |
|---|---|---|
| **E1** | Ata de abertura da urna | E4 |
| **E2** | Registro de autenticação da urna | — |
| **E3** | Planilha duplicada (rascunho) | *não entra na cadeia* |
| **E4** | Termo de lacre da urna | E2 |
| **E5** | Boletim em rascunho | *não entra na cadeia* |
| **E6** | Boletim final assinado | E1 |

A narrativa sustenta cada dependência: só se **lacra** uma urna **autenticada**
(E4 exige E2); só se **abre** uma urna **lacrada**, e a abertura é registrada na
ata (E1 exige E4); só se **emite o boletim final** depois da ata (E6 exige E1).

Isso produz **exatamente uma ordem válida**: `E2 → E4 → E1 → E6` — a mesma
sequência sugerida pelo enunciado. A diferença é que o jogador a **deduz** das
regras em vez de receber a resposta posição por posição.

### 2.3 Regras formais

- **F2.1 (origem)** Só a **frente da fila** ou o **topo da pilha** podem ser
  movidos. Fila é FIFO; pilha é LIFO.
- **F2.2 (capacidade)** A pilha temporária comporta no máximo **3** evidências.
  Empilhar além disso é recusado.
- **F2.3 (dependência)** Uma evidência só entra na custódia quando **todas as que
  ela depende já estão lá**. *Motivo ao falhar:* "E1 não pode entrar ainda:
  depende de E4, que não está na custódia."
- **F2.4 (rascunho)** E3 e E5 são rascunhos e **não podem** entrar na custódia.
  Devem seguir para o descarte.
- **F2.5 (descarte)** Evidência que pertence à cadeia **não pode** ser
  descartada. *Motivo:* "E2 faz parte da cadeia de custódia e não pode ser
  descartada."
- **F2.6 (desfazer)** O histórico é uma pilha. Desfazer reverte a última jogada
  válida; antes de reverter, o jogo confere que o topo do destino corresponde ao
  item que está sendo devolvido. Se não corresponder, recusa e não mexe em nada.

**Todas as regras pedem apenas (lista/alvo, elemento) → {ok, motivo}**, como a
seção 6.3 exige. Nenhuma consulta "qual é a posição esperada".

> **Nota — existe um segundo modo.** A exigência F2.3 é *dado*, não código: o
> conjunto de dependências é declarado em `urna/dados/evidencias.py`. Retirando
> a exigência `E1 exige E4`, a mesma regra passa a aceitar **seis** ordens
> válidas em vez de uma. Esse modo (`ordem_parcial`) está implementado e é
> ativado só por configuração — veja a seção 7.1. A explicação e o código são os
> mesmos; o que muda é o conjunto de dados.

### 2.4 Sucesso e caminho único

A fase termina quando **a fila e a pilha estão vazias**, a custódia contém as
quatro evidências numa ordem que satisfaz as dependências e os dois rascunhos
estão no descarte.

Existe **uma única ordem válida** de custódia — `E2 → E4 → E1 → E6` — mas **duas
sequências de ações** chegam lá (a segunda desperdiça um empilhamento de E3). O
caminho direto exige usar as três estruturas de fato:

```
início   fila: E1 E2 E3 E4 E5 E6    pilha: []        custódia: []
guardar  E1                         pilha: [E1]
aceitar  E2                         pilha: [E1]      custódia: E2
descartar E3                                          descarte: E3
aceitar  E4                         pilha: [E1]      custódia: E2 E4
descartar E5                                          descarte: E3 E5
aceitar  E1 (topo da pilha)                          custódia: E2 E4 E1
aceitar  E6                                          custódia: E2 E4 E1 E6  ✓
```

O jogador **precisa** empilhar E1 para liberar E2 — a fila não deixa escolher. É
essa obrigação que dá sentido à pilha, em vez de deixá-la decorativa.

**Becos sem saída existem — e é isso que dá sentido ao desfazer.** Verifiquei por
busca exaustiva (37 estados alcançáveis, 2 caminhos até a solução, 6 becos). O erro
natural é **empilhar E6** em vez de aceitá-lo:

```
guardar E1 -> aceitar E2 -> descartar E3 -> aceitar E4 -> descartar E5 -> guardar E6
```

A custódia fica `E2 E4` e a pilha fica `[E1, E6]`. E6 exige E1, que está preso
embaixo dele; a pilha está cheia e a fila, vazia. Só sai desfazendo. É exatamente
o caso de teste que a seção 6.4 pede ("o histórico de ações deve permitir desfazer
pelo menos as últimas operações válidas").

Empilhar E1 no início **não** é beco sem saída — é obrigatório, porque a fila
entrega E1 antes de E2.

### 2.5 Feedback

Em vez de "a posição 2 exige E4", a mensagem é a **regra violada**:

> E4 não pode entrar ainda: depende de E2, que não está na custódia.

O jogador precisa entender a cadeia, não decorar índices.

---

## 3. Fase 3 — O Mapa das Seções

**Selo:** da Rota.

**Objetivo verificável.** Ir da Central de Auditoria ao Centro de Validação,
coletando todas as pistas exigidas, sem violar portas e sem estourar a energia.

**Regras** (implementadas em `cenario.py` como R1–R5)

- **F3.1** Só se move entre locais ligados por uma conexão.
- **F3.2** Entrar num local guardado por porta exige a pista que a libera.
- **F3.3** Cada movimento custa o peso da conexão e exige energia suficiente.
- **F3.4** Ao entrar num local com pista, ela é coletada e libera as portas que
  dependem dela.
- **F3.5** O objetivo é estar no destino **com todas as pistas exigidas**. Chegar
  ao destino sem elas é possível e o jogo avisa exatamente o que falta.

**Recursos da fase**

- **Desfazer** movimento (pilha de estados anteriores).
- **AVL de estados visitados**: ao entrar num estado já explorado, o jogo avisa
  — "você já esteve nesta mesma configuração (posição, pistas, portas, energia)".
  Não é erro; é informação.
- **Dica do solver**: mostra apenas o **próximo passo** de uma solução a partir
  do estado atual. Se não houver solução, diz isso e sugere desfazer ou
  reiniciar.

**Sucesso.** Estado final que satisfaz R5.

---

## 4. Fase 4 — O Cofre dos Estados

**Selo:** da Memória.

**Objetivo verificável.** Distinguir estados equivalentes de distintos e operar a
árvore AVL corretamente.

**Quatro tarefas, todas verificadas**

- **F4.1 (classificar)** Três pares de estados, cada um para julgar *equivalentes*
  ou *distintos*, com justificativa:
  1. mesma posição, com e sem a pista AUTH → **distintos** (as ações mudam);
  2. mesmas pistas coletadas em ordens diferentes → **equivalentes** (a chave
     canônica ordena as listas);
  3. mesma posição e pistas, energia diferente → **distintos**.
- **F4.2 (inserir)** Inserir uma sequência de estados na AVL pela chave canônica.
- **F4.3 (rotação)** Provocar ao menos uma rotação, com a árvore **antes e
  depois** desenhada em texto, mostrando `h=` e `fb=` em cada nó.
- **F4.4 (duplicata)** Tentar inserir uma chave repetida e obter a recusa.
- **F4.5 (busca)** Buscar uma chave existente e uma inexistente, vendo o caminho
  percorrido e o número de comparações.

**Regras**

- **F4.6** A chave de estado é `posicao|pistas|portas|energia`, com pistas e
  portas **ordenadas**. Ordem de coleta não distingue estados.
- **F4.7** Chave repetida é rejeitada sem alterar a árvore.
- **F4.8** A fase só é concluída com as cinco tarefas cumpridas.

**Sucesso.** As cinco tarefas. O jogo exibe altura final, total de rotações por
tipo (LL, RR, LR, RL) e confirma as invariantes.

---

## 5. Fase 5 — A Auditoria Final

**Selo:** da Verificação.

**Objetivo verificável.** Emitir um relatório de consistência da apuração
simulada, com todas as regras satisfeitas.

**Cinco passos, na ordem**

1. **Selecionar o lote** de registros a auditar (subconjunto do arquivo).
2. **Ordenar** o lote pela chave composta.
3. **Montar a custódia** — usando a do jogador (revalidada) ou uma obtida pelo
   solver.
4. **Percorrer a trilha** no mapa — usando a rota do jogador (revalidada) ou uma
   obtida pelo solver.
5. **Emitir o relatório**, que avalia seis regras:

| Regra | O que confere |
|---|---|
| **R1** | Identificadores únicos no lote |
| **R2** | Lote na ordem exigida e sem registro perdido |
| **R3** | Conciliação: a contagem por opção confere com os registros válidos |
| **R4** | Custódia na sequência válida |
| **R5** | Trilha válida pelas regras do mapa |
| **R6** | Custo da trilha dentro da energia disponível |

**Regras**

- **F5.1** Custódia e trilha do jogador são **revalidadas do zero** pelas mesmas
  funções que validam a jogada. Não valem por terem sido feitas antes.
- **F5.2** A saída do solver passa pela mesma revalidação. Não há dois caminhos
  de verificação.
- **F5.3** O relatório é **consistente** apenas se as seis regras passarem.
- **F5.4** O jogo apresenta custo/energia, estados explorados e tempo, e compara
  BFS × DFS em **dois cenários de tamanhos diferentes**.

**Sucesso.** Relatório com as seis regras satisfeitas. É o quinto selo e abre o
Cofre de Verificação.

---

## 6. Rastreabilidade — conceito → fase → evidência

Todos os itens da seção 10 do enunciado, e onde cada um aparece:

| Conteúdo | Fase | Evidência no jogo |
|---|---|---|
| Vetores e registros | 1 | tabela do lote, `Registro`, `RepositorioRegistros` |
| Aleatoriedade e seed | 1 | embaralhamento reproduzível, seed no menu |
| Bubble / Merge / Quick | 1 e 5 | Fase 1 escolhe o algoritmo; Fase 5 reordena o lote |
| Recursão | 1, 3 e 5 | Merge/Quick, DFS recursiva, solver |
| Pilha | 2, 3 | histórico e desfazer; estados anteriores |
| Fila | 2 | fila de entrada da triagem |
| Lista ligada | 2 | trilha de custódia |
| Grafos | 3 | mapa por lista de adjacência |
| BFS / DFS | 3 e 5 | dica do solver e comparação final |
| Árvore de busca | 3 e 5 | árvore da exploração exibida |
| AVL | 3, 4 e 5 | visitados do solver; Fase 4 |
| Testes e complexidade | todas | suíte automatizada + relatório |

---

## 7. Decisões tomadas

### 7.1 Fase 2 — regra de dependência, com o outro modo disponível

**Decidido:** a regra de dependência é o padrão. A versão de ordem parcial
**também está implementada** e pode ser ativada por configuração, sem tocar em
código.

Os dois modos existem em `urna/dados/evidencias.py`, como dados:

- `dependencia` (padrão) — E4 exige E2, E1 exige E4, E6 exige E1. **Uma** ordem
  válida: `E2 → E4 → E1 → E6`, a sequência do enunciado.
- `ordem_parcial` — a exigência "E1 exige E4" é retirada. Restam E4 exige E2 e
  E6 exige E1, o que admite **seis** ordens válidas.

Nos dois modos as regras de movimentação entre fila, pilha e lista são
idênticas; muda apenas o conjunto de dependências. Portanto não há dois motores
de regra — há um motor e dois conjuntos de dados, o que mantém a manutenção
simples e a explicação honesta.

**Como trocar de modo.** Por arquivo de configuração (`urna.json` na pasta de
execução, ou o caminho que for indicado):

```json
{ "modo_custodia": "ordem_parcial" }
```

Ou por argumento, quando o ponto de entrada existir:

```bash
python3 -m urna --modo-custodia ordem_parcial
```

**Por que o padrão é a dependência.** Ela preserva a resposta que o enunciado
sugere, produz uma única ordem (mais fácil de demonstrar e de corrigir) e a
narrativa sustenta cada elo. O modo de ordem parcial fica disponível para
demonstrações em que se queira aceitar várias respostas, ao custo de uma
narrativa mais frouxa: a ata poderia, nele, ser redigida antes do lacre.

### 7.2 Fase 5 — refeita do zero

**Decidido:** a Fase 5 **não herda** a custódia nem a trilha das fases 2 e 3.

A fase gera um arquivo próprio (derivado da seed, com deslocamento), e o jogador
seleciona o lote, ordena, monta a custódia e percorre a trilha outra vez. O que
se reaproveita são os **módulos e as regras**, não o estado.

Consequência prática: a Fase 5 tem as suas próprias instâncias de `Triagem` e
`Fase3`, e concluí-la exige refazer os dois percursos. Isso também elimina a
pergunta "e se o jogador mudou de ideia nas fases anteriores?" — não há estado
anterior a herdar.

### 7.3 Fase 3 — mapa oficial como padrão

**Decidido:** o mapa **oficial** (9 locais, 13 conexões) é o padrão. O
**protótipo** (6 locais) serve como opção fácil, útil para a primeira
demonstração e para quem quer entender as regras rápido. O **extenso** (13
locais, 4 pistas, 3 portas encadeadas) serve como difícil e é o cenário da
comparação BFS × DFS no relatório.

A escolha é configuração (`mapa` em `urna.json`), não código.
