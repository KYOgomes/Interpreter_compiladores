#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Interpretador de Bytecode - Maquina de Pilha
Disciplina: Compiladores - PUC Minas

Como rodar:
    python interpretador.py < programa.txt
ou:
    python interpretador.py programa.txt

O programa em bytecode e lido da entrada padrao (ou de um arquivo passado
como argumento) e o resultado da execucao e escrito na saida padrao.
"""

import sys

# ---------------------------------------------------------------------------
# Constantes
# ---------------------------------------------------------------------------

# A linguagem trabalha com inteiros de 32 bits com sinal. Quando uma operacao
# estoura esse limite, o valor "da a volta" (wraparound), como em C/Java.
INT_BITS = 32
INT_MOD = 1 << INT_BITS          # 2**32
INT_MIN = -(1 << (INT_BITS - 1)) # -2147483648

# Tamanho maximo da pilha. Se um programa empilhar mais que isso (ex.: um laco
# infinito que so faz PUSH), dizemos que houve "stack overflow".
MAX_STACK = 1_000_000


def wrap32(n):
    """Mantem n dentro do intervalo de um inteiro de 32 bits com sinal."""
    return ((n - INT_MIN) % INT_MOD) + INT_MIN


def div_trunc(a, b):
    """Divisao inteira truncando em direcao a zero (estilo C/Java)."""
    q = abs(a) // abs(b)
    return -q if (a < 0) != (b < 0) else q


def mod_trunc(a, b):
    """Resto cujo sinal acompanha o dividendo (estilo C/Java)."""
    r = abs(a) % abs(b)
    return -r if a < 0 else r


class VMError(Exception):
    """Erro de execucao (divisao por zero, pilha cheia/vazia, etc.)."""
    def __init__(self, mensagem):
        super().__init__(mensagem)
        self.mensagem = mensagem


# ---------------------------------------------------------------------------
# 1a passagem: ler o texto e transformar em uma lista de instrucoes
# ---------------------------------------------------------------------------

def montar(texto):
    """
    Le o codigo-fonte em bytecode e devolve:
      - instrucoes: lista de tuplas (opcode, operando)
      - rotulos:    dicionario { nome_do_rotulo -> indice da instrucao }

    Linhas vazias, comentarios (#...) e rotulos NAO viram instrucoes.
    Rotulos podem aparecer de duas formas:
        LABEL nome        (ex.: LABEL loop_start)
        nome:             (ex.: ELSE_BLOCK:)
    """
    instrucoes = []
    rotulos = {}

    for linha_bruta in texto.splitlines():
        # remove comentario depois de '#'
        linha = linha_bruta.split('#', 1)[0].strip()
        if not linha:
            continue  # linha vazia -> ignorada

        # rotulo na forma "nome:"
        if linha.endswith(':'):
            nome = linha[:-1].strip()
            rotulos[nome] = len(instrucoes)
            continue

        partes = linha.split()
        opcode = partes[0].upper()

        # rotulo na forma "LABEL nome"
        if opcode == 'LABEL':
            nome = partes[1]
            rotulos[nome] = len(instrucoes)
            continue

        operando = partes[1] if len(partes) > 1 else None
        instrucoes.append((opcode, operando))

    return instrucoes, rotulos


def resolver_alvo(operando, rotulos):
    """
    Descobre para qual indice de instrucao um salto deve ir.
    O alvo pode ser o nome de um rotulo (JMP loop_start) ou um numero
    que representa o indice da instrucao (JZ 28).
    """
    if operando in rotulos:
        return rotulos[operando]
    try:
        return int(operando)
    except (TypeError, ValueError):
        raise VMError("invalid jump target")


# ---------------------------------------------------------------------------
# 2a passagem: executar as instrucoes
# ---------------------------------------------------------------------------

def executar(instrucoes, rotulos, saida, entrada):
    pilha = []        # pilha de inteiros
    memoria = {}      # variaveis: nome -> valor
    pc = 0            # apontador para a proxima instrucao
    n = len(instrucoes)

    def empilhar(valor):
        if len(pilha) >= MAX_STACK:
            raise VMError("stack overflow")
        pilha.append(wrap32(valor))

    def desempilhar():
        if not pilha:
            raise VMError("stack underflow")
        return pilha.pop()

    while 0 <= pc < n:
        opcode, operando = instrucoes[pc]
        pc += 1  # avanca; os saltos vao sobrescrever o pc quando precisarem

        # ---- aritmetica e pilha ----
        if opcode == 'PUSH':
            empilhar(int(operando))
        elif opcode == 'POP':
            desempilhar()
        elif opcode == 'ADD':
            b = desempilhar(); a = desempilhar(); empilhar(a + b)
        elif opcode == 'SUB':
            b = desempilhar(); a = desempilhar(); empilhar(a - b)
        elif opcode == 'MUL':
            b = desempilhar(); a = desempilhar(); empilhar(a * b)
        elif opcode == 'DIV':
            b = desempilhar(); a = desempilhar()
            if b == 0:
                raise VMError("div by zero")
            empilhar(div_trunc(a, b))
        elif opcode == 'MOD':
            b = desempilhar(); a = desempilhar()
            if b == 0:
                raise VMError("div by zero")
            empilhar(mod_trunc(a, b))
        elif opcode == 'NEG':
            a = desempilhar(); empilhar(-a)

        # ---- variaveis ----
        elif opcode == 'STORE':
            memoria[operando] = desempilhar()
        elif opcode == 'LOAD':
            empilhar(memoria.get(operando, 0))

        # ---- fluxo de controle ----
        elif opcode == 'JMP':
            pc = resolver_alvo(operando, rotulos)
        elif opcode == 'JZ':
            if desempilhar() == 0:
                pc = resolver_alvo(operando, rotulos)
        elif opcode == 'JNZ':
            if desempilhar() != 0:
                pc = resolver_alvo(operando, rotulos)
        elif opcode == 'HALT':
            return

        # ---- comparacoes (empilham 1 para verdadeiro, 0 para falso) ----
        elif opcode == 'EQ':
            b = desempilhar(); a = desempilhar(); empilhar(1 if a == b else 0)
        elif opcode == 'NEQ':
            b = desempilhar(); a = desempilhar(); empilhar(1 if a != b else 0)
        elif opcode == 'LT':
            b = desempilhar(); a = desempilhar(); empilhar(1 if a < b else 0)
        elif opcode == 'GT':
            b = desempilhar(); a = desempilhar(); empilhar(1 if a > b else 0)
        elif opcode == 'LE':
            b = desempilhar(); a = desempilhar(); empilhar(1 if a <= b else 0)
        elif opcode == 'GE':
            b = desempilhar(); a = desempilhar(); empilhar(1 if a >= b else 0)

        # ---- funcoes e E/S ----
        elif opcode == 'CALL':
            empilhar(pc)                       # guarda o endereco de retorno
            pc = resolver_alvo(operando, rotulos)
        elif opcode == 'RET':
            pc = desempilhar()                 # volta para o endereco de retorno
        elif opcode == 'PRINT':
            # PRINT mostra o topo da pilha SEM desempilhar (ver tabela do enunciado).
            if pilha:
                saida.write(str(pilha[-1]) + "\n")
        elif opcode == 'READ':
            linha = entrada.readline()
            empilhar(int(linha.strip()) if linha.strip() else 0)

        # ---- instrucao desconhecida -> ignorada ----
        else:
            pass

    # Se o pc saiu do intervalo das instrucoes, a execucao termina normalmente.


# ---------------------------------------------------------------------------
# Ponto de entrada
# ---------------------------------------------------------------------------

def main():
    # Garante que a saida use '\n' (LF) em qualquer sistema operacional.
    # No Windows o padrao seria '\r\n' (CRLF), o que nao bate com a saida
    # esperada dos testes nem com a correcao em Linux/Mac.
    try:
        sys.stdout.reconfigure(newline='\n', encoding='utf-8')
    except (AttributeError, ValueError):
        pass

    if len(sys.argv) > 1:
        # programa vem de um arquivo; a entrada padrao fica livre para o READ
        with open(sys.argv[1], encoding='utf-8') as f:
            texto = f.read()
        entrada = sys.stdin
    else:
        # programa vem da entrada padrao
        texto = sys.stdin.read()
        entrada = sys.stdin

    instrucoes, rotulos = montar(texto)

    try:
        executar(instrucoes, rotulos, sys.stdout, entrada)
    except VMError as e:
        sys.stdout.write("# error: " + e.mensagem + "\n")


if __name__ == "__main__":
    main()
