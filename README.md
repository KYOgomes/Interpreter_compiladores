# Interpretador de Bytecode

Trabalho prático da disciplina de **Compiladores** — PUC Minas.

Um interpretador de bytecode para uma **máquina de pilha**. O programa lê um
código em bytecode (texto), executa instrução por instrução usando uma pilha de
inteiros de 32 bits e imprime o resultado na saída padrão.

## Como rodar

```bash
# lendo de um arquivo
python interpretador.py exemplos/01_soma.txt

# lendo da entrada padrão
python interpretador.py < exemplos/01_soma.txt
```

## Como funciona

O interpretador trabalha em duas passagens:

1. **Montagem** (`montar`): lê o texto, ignora comentários (`#...`), linhas
   vazias e rótulos, e gera a lista de instruções `(opcode, operando)`.
2. **Execução** (`executar`): percorre as instruções usando um *program counter*,
   manipulando a pilha e a memória de variáveis.

Detalhes:
- Inteiros de **32 bits com sinal** (com *wraparound* em overflow, estilo C/Java).
- Divisão e módulo truncam em direção a zero (estilo C/Java).
- Pilha limitada a 1.000.000 de elementos (*stack overflow*).
- Erros de execução (divisão por zero, pilha vazia/cheia, etc.) são reportados
  como `# error: <mensagem>`.

## Instruções

| Categoria      | Opcodes |
|----------------|---------|
| Pilha          | `PUSH n`, `POP` |
| Aritmética     | `ADD`, `SUB`, `MUL`, `DIV`, `MOD`, `NEG` |
| Variáveis      | `STORE nome`, `LOAD nome` |
| Comparações    | `EQ`, `NEQ`, `LT`, `GT`, `LE`, `GE` (empilham 1 ou 0) |
| Fluxo          | `JMP alvo`, `JZ alvo`, `JNZ alvo`, `HALT` |
| Funções        | `CALL alvo`, `RET` |
| Entrada/Saída  | `PRINT` (mostra o topo sem desempilhar), `READ` |

Rótulos podem ser escritos de duas formas: `LABEL nome` ou `nome:`. Os saltos
podem usar o nome do rótulo ou o índice numérico da instrução.

## Exemplo

```
PUSH 3
PUSH 5
ADD
STORE x
LOAD x
PRINT
```

Saída:

```
8
```

Mais exemplos na pasta [exemplos/](exemplos/).

## Testes

Os casos de teste ficam em [TEST/](TEST/) no formato `inN` (entrada) e `outN`
(saída esperada). Para rodar todos e ver o resumo PASS/FAIL:

```bash
python roda_testes.py
```

## Arquivos

- [interpretador.py](interpretador.py) — o interpretador.
- [roda_testes.py](roda_testes.py) — executa a bateria de testes.
- [exemplos/](exemplos/) — programas de exemplo.
- [TEST/](TEST/) — casos de teste de entrada/saída.
