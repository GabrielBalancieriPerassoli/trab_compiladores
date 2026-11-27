# Compilador Coda

Trabalho da disciplina de Compiladores da UEM, com a Profa. Valéria Feltrim.

Dupla: Gabriel Balancieri Perassoli e Felipe Matheus.

Compilador da linguagem Coda feito em Python com o PLY 3.11. O programa passa pela análise léxica, pela análise sintática (que monta a AST) e pela análise semântica, e no final é gerado o código para a MEPA.

## Requisitos

- Python 3.10 ou mais novo.
- O PLY já está na pasta `ply/`, então não precisa instalar nada.

## Como compilar

```
python coda.py programa.txt
```

O código MEPA sai na tela. Para gravar num arquivo, passe o nome do arquivo de saída:

```
python coda.py programa.txt programa.mepa
```

Se o programa tiver erro léxico, sintático ou semântico, o compilador mostra as mensagens com a linha de cada erro e não gera código.

A mensagem `Generating LALR tables` é do próprio PLY e aparece toda vez. Ela vai para a saída de erro, então não entra no arquivo `.mepa`.

## Como executar o código MEPA

Com o interpretador da MEPA descompactado numa pasta `mepa`:

```
python mepa/mepa_pt.py --progfile programa.mepa
```

Se o programa tiver `read`, o interpretador fica esperando os valores no terminal.

Exemplo com o fatorial recursivo dos testes:

```
python coda.py testes/mepa/fatorial.txt fatorial.mepa
python mepa/mepa_pt.py --progfile fatorial.mepa
```

Digitando `5`, a saída é `120`.

## Arquivos

| Arquivo | O que faz |
|---|---|
| `coda.py` | programa principal: lê o arquivo, roda as análises e gera o MEPA (ou mostra uma etapa, com as opções abaixo) |
| `lexico.py` | análise léxica |
| `sintatico.py` | análise sintática com o PLY, monta a AST |
| `arvore_ast.py` | classes dos nós da AST e a função que imprime a árvore |
| `visitador.py` | classe base dos visitadores (usada pelo semântico e pelo gerador) |
| `tabela_simbolos.py` | tabela de símbolos |
| `semantico.py` | análise semântica |
| `mepa.py` | gerador de código MEPA |
| `testes/` | programas de teste, separados por fase, e os testes da professora em `testes/professora` |
| `ply/` | biblioteca PLY 3.11 |

## Vendo cada etapa

```
python coda.py testes/mepa/fatorial.txt --tokens
python coda.py testes/mepa/fatorial.txt --ast
python coda.py testes/mepa/fatorial.txt --tabela
```

- `--tokens` lista os tokens, com a linha e o valor de cada um.
- `--ast` mostra a árvore depois da análise semântica, já com o símbolo da tabela ligado a cada declaração e a cada nome usado.
- `--tabela` mostra todos os símbolos declarados: variáveis globais, funções (com os tipos dos parâmetros), parâmetros e variáveis locais.

Com uma dessas opções, o compilador mostra só a etapa pedida, junto com os erros que encontrar, e não gera MEPA.

## Testes

- `testes/lexico`: use `--tokens`.
- `testes/sintatico`: use `--ast`. Os arquivos que começam com `erro_` devem dar erro sintático. Os outros devem mostrar a árvore. Esses testes conferem só a gramática, então alguns usam nomes não declarados e mostram erros semânticos depois da árvore.
- `testes/semantico`: use `--tabela`. Cada arquivo tem erros de um tipo, menos o `declaracoes_ok.txt`, que é aceito.
- `testes/mepa`: compile e rode no interpretador da MEPA.
- `testes/professora`: os programas de teste da professora. Os `erro_` são rejeitados com a mensagem e a linha do erro, e os `ok_` geram MEPA com a saída esperada. O `ok_02` ainda tem declarações no meio dos comandos e é rejeitado, porque a especificação exige as declarações no começo; isso foi avisado à professora.

## Decisões de implementação

- A tabela de símbolos é uma pilha de escopos: o escopo global (nível 0) e um escopo para cada função (nível 1). A busca vai do topo para a base, então uma variável local esconde uma global com o mesmo nome.
- A análise semântica não para no primeiro erro: os erros são guardados e mostrados no final, em ordem de linha. Se tiver erro léxico ou sintático, a análise semântica não roda. Com qualquer erro, nenhum código MEPA é gerado.
- A chamada de função usa `CHPR p,k`. Os argumentos são empilhados na ordem da declaração: o primeiro parâmetro fica em `-(n+4)` e o último em `-5`, o valor de retorno fica em `-(n+5)` e as variáveis locais começam em `0`.
- O `&&` e o `||` calculam os dois lados e depois aplicam `CONJ` ou `DISJ`.
