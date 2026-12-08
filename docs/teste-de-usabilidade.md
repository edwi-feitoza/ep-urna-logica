# Teste de usabilidade — protocolo e registro

Documento operacional. Serve para conduzir o teste exigido na seção 13, etapa 12
do enunciado — *"façam uma pessoa que não programou o jogo tentar jogar sem
explicações orais de ninguém, nem mesmo de você"* — e para registrar o resultado
no relatório técnico (§7 e §10).

O critério de avaliação mais caro do trabalho (20 pontos, "Corretude funcional e
jogabilidade") depende de uma pessoa que **não** conhece o jogo conseguir jogar
sozinha. Este teste é a única forma de saber se isso acontece.

---

## 1. O que o teste mede

Não é se o jogo tem defeitos. É se uma pessoa de fora consegue:

1. descobrir o que fazer sem que ninguém explique;
2. perceber que errou e entender por quê;
3. terminar pelo menos uma fase sem socorro.

O que **não** se mede: velocidade de digitação, conhecimento prévio de terminal,
ou se a pessoa "gosta" do jogo.

---

## 2. Preparação

Antes de chamar alguém:

- [ ] O jogo roda: `python3 -m urna --liberar-fases`
- [ ] Você tem uma cópia do guia para entregar: `docs/guia-do-jogador.md`
- [ ] Você tem como registrar a sessão (anotar à mão serve; gravar a tela ajuda)
- [ ] Você reservou 25 a 40 minutos, sem pressa
- [ ] Você **não** vai tocar no teclado durante a sessão

**Perfil do participante:** alguém que não viu o código e não participou do
desenvolvimento. Idealmente, alguém com pouca familiaridade com jogos — é o
perfil da avaliadora, e é onde os problemas aparecem.

Se possível, faça com **duas** pessoas: uma mais próxima do perfil da professora
e uma com perfil técnico. Comparem.

---

## 3. O que dizer e o que não dizer

O enunciado proíbe explicação oral. Isso é mais difícil do que parece: a
tentação de ajudar é forte, e qualquer ajuda invalida a medição.

### Diga isto, uma vez, no começo

> "Vou pedir que você jogue um jogo que eu desenvolvi. Eu não vou explicar nada
> porque o que me interessa é justamente saber se o jogo se explica sozinho.
> Não existe erro da sua parte: se algo não fizer sentido, o problema é do jogo
> e é exatamente isso que eu quero descobrir. Pode falar em voz alta o que está
> pensando, se quiser. Vou ficar em silêncio."

Entregue o guia e diga apenas:

> "Este é o guia. Use como quiser."

### Não diga

- "primeiro você clica em..." — **qualquer** instrução de como jogar;
- "ah, isso aí é porque..." — **qualquer** explicação de regra;
- "não, é o 3, não o 2" — **qualquer** correção de comando;
- "tenta de novo" — sugestão de ação;
- "isso, isso" — incentivo que indique que acertou.

### O que fazer em vez de ajudar

| Situação | O que fazer |
|---|---|
| A pessoa travou e olha para você | "o que você esperava que acontecesse?" |
| A pessoa pergunta como fazer | "o que o guia diz sobre isso?" ou "o que você tentaria?" |
| A pessoa pergunta se está certo | "o que a tela está te dizendo?" |
| A pessoa desiste | anote o ponto exato e pergunte por quê. Não insista. |

Anote **cada** vez que você teve vontade de intervir. Isso é dado, não vergonha.

---

## 4. Roteiro de tarefas

Peça uma tarefa por vez. Não mostre a próxima antes de terminar a anterior.

**Tarefa 1 — começar**

> "Abra o jogo e comece a jogar."

Observa: acha o comando? entende o menu? percebe que só a Fase 1 está liberada?

**Tarefa 2 — Fase 1**

> "Resolva a primeira fase."

Observa: entende que precisa escolher critério e algoritmo? Lê a mensagem de
recusa? Deduz a chave composta, ou tenta aleatoriamente?

**Tarefa 3 — Fase 2**

> "Resolva a Fase 2."

Observa: entende a diferença entre fila, pilha e lista? Percebe que precisa
guardar E1? Lê os motivos de recusa? Usa o desfazer quando trava?

**Tarefa 4 — Fase 3** (se houver tempo)

> "Resolva a Fase 3."

Observa: entende que a porta bloqueada exige uma pista? Percebe que precisa
voltar pelo mesmo caminho? Usa a dica do solver, ou tenta no escuro?

**Tarefa 5 — livre**

> "Explore o que mais quiser por dois minutos."

Observa: vai para Resolver? Instruções? Entende o que é o solver?

Se o tempo acabar antes, registre onde parou. **Não** faça todas as tarefas à
força: um teste honesto de 20 minutos vale mais que um de 60 com você ajudando.

---

## 5. Ficha de observação

Preencha durante a sessão, não depois. Uma linha por tarefa.

```
Participante: ____________________   Data: ____/____/______
Perfil (não técnico / técnico): __________  Conhece jogos? ( ) pouco ( ) médio ( ) muito

TAREFA 1 — Começar
  Conseguiu sem ajuda?          ( ) sim  ( ) não  ( ) parcial
  Tempo até a primeira jogada:  ______ min
  Onde hesitou: ______________________________________________
  Precisou do guia?             ( ) não  ( ) sim, para: ______________
  Falas marcantes: ___________________________________________

TAREFA 2 — Fase 1
  Conseguiu sem ajuda?          ( ) sim  ( ) não  ( ) parcial
  Tempo: ______ min   Tentativas erradas antes de acertar: ______
  Leu a mensagem de recusa?     ( ) sim  ( ) não
  Deduziu o critério ou chutou? ( ) deduziu  ( ) chutou  ( ) guia
  Onde hesitou: ______________________________________________

TAREFA 3 — Fase 2
  Conseguiu sem ajuda?          ( ) sim  ( ) não  ( ) parcial
  Tempo: ______ min
  Entendeu fila × pilha?        ( ) sim  ( ) não
  Usou o desfazer?              ( ) sim  ( ) não  ( ) não precisou
  Confundiu-se com a numeração
  das movimentações?            ( ) sim  ( ) não
  Onde hesitou: ______________________________________________

TAREFA 4 — Fase 3
  Conseguiu sem ajuda?          ( ) sim  ( ) não  ( ) parcial
  Tempo: ______ min
  Entendeu o bloqueio da porta? ( ) sim  ( ) não
  Percebeu que precisava voltar? ( ) sim  ( ) não
  Usou a dica?                  ( ) sim  ( ) não
  Onde hesitou: ______________________________________________

TAREFA 5 — Exploração livre
  Para onde foi: _____________________________________________
  Entendeu o modo Resolver?     ( ) sim  ( ) não

VEZES EM QUE VOCÊ QUIS INTERVIR: ______
  Em quê: ____________________________________________________
```

---

## 6. Entrevista final

Só depois de encerrar as tarefas. Cinco perguntas, abertas:

1. "Em que momento você ficou mais perdido?"
2. "Teve alguma mensagem que você não entendeu? Qual?"
3. "O que você achou que ia acontecer e aconteceu diferente?"
4. "Se você tivesse que explicar esse jogo para outra pessoa, o que diria?"
5. "O guia ajudou? Em que ponto ele não bastou?"

A pergunta 4 é a mais reveladora: se a pessoa consegue explicar o jogo, ela
entendeu. Se não consegue, o jogo não se explicou.

---

## 7. Como classificar os achados

Cada problema encontrado recebe uma severidade. Isso evita tratar tudo como
urgente e ajuda a priorizar o que corrigir antes da entrega.

| Severidade | Critério | Ação |
|---|---|---|
| **Bloqueante** | a pessoa não consegue continuar sem ajuda | corrigir antes de entregar |
| **Grave** | consegue, mas só por tentativa e erro prolongada | corrigir se possível |
| **Moderado** | hesitação clara, contornada sozinha | corrigir se sobrar tempo |
| **Leve** | incômodo estético ou de redação | anotar como melhoria futura |

Registre também os **acertos**: o que funcionou sem explicação é evidência de que
a interface está clara, e o relatório precisa disso tanto quanto dos problemas.

---

## 8. Suspeitas a confirmar

Coisas que o desenvolvimento levantou e que o teste deve confirmar ou refutar.
Não induza o participante — apenas observe se acontecem.

1. **Numeração móvel na Fase 2.** As movimentações são numeradas conforme
   disponibilidade: com a pilha vazia há 3 opções; depois de guardar algo, 5. O
   número `[2]` significa coisas diferentes em momentos diferentes. *Hipótese: o
   participante decora o número e se confunde.*
2. **O "voltar" da Fase 3.** A solução do mapa oficial exige voltar de E para C.
   *Hipótese: o participante não considera retroceder como jogada válida.*
3. **A pilha da Fase 2.** Se não perceber que E1 precisa ser guardado, o
   participante fica tentando "aceitar E1" e recebendo recusa. *Hipótese: entende
   a dependência, mas não a necessidade da pilha.*
4. **O guia.** *Hipótese: as seções "Solução (abra só se travar)" são abertas cedo
   demais.* Observe se o participante abre antes de tentar.
5. **O terminal.** Copiar o comando, achar a pasta, o tamanho da fonte.
   *Hipótese: é o primeiro atrito, antes mesmo do jogo.*

---

## 9. Registro no relatório

O resultado vai em duas seções do relatório técnico:

**§7 (Testes)** — um parágrafo com: quem participou (perfil, sem identificação),
quanto tempo durou, quais tarefas completou, e a tabela de achados com
severidade. Se houver correção feita depois do teste, registre o antes e o
depois.

**§10 (Dificuldades e limitações)** — o que **não** foi possível resolver, e por
quê. Uma limitação declarada vale mais que uma omissão percebida.

Modelo de parágrafo:

> Realizamos um teste de usabilidade com [N] participantes que não participaram
> do desenvolvimento ([perfil]). A sessão durou [X] minutos e seguiu o protocolo
> de `docs/teste-de-usabilidade.md`, sem nenhuma explicação oral. [Nome ou "O
> participante"] completou [N] das 5 tarefas. Foram identificados [N] problemas:
> [N] bloqueantes, [N] graves, [N] moderados. Os bloqueantes foram corrigidos
> ([descrever]) e [o que ficou pendente] permanece como limitação.

---

## 10. Depois do teste

1. Corrija o que for **bloqueante**. Nada mais importa se a pessoa não consegue
   jogar.
2. Rode os testes automatizados de novo: `python3 -m unittest discover -s tests`.
3. Se mudou regra, atualize `docs/guia-do-jogador.md` e `docs/regras-das-fases.md`.
4. **Não** reescreva o registro do teste para parecer melhor. O relatório pede
   transparência, e a banca compara o relato com a demonstração.
