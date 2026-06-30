#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Roda o interpretador contra os casos da pasta TEST/ (in1..inN x out1..outN)
e mostra um resumo de PASS/FAIL.

Uso:
    python roda_testes.py
"""

import os
import sys
import subprocess

AQUI = os.path.dirname(os.path.abspath(__file__))
INTERP = os.path.join(AQUI, "interpretador.py")
PASTA_TESTES = os.path.join(AQUI, "TEST")


def normaliza(texto):
    # ignora diferencas de \r\n vs \n e de quebra de linha no final do arquivo
    return texto.replace("\r\n", "\n").rstrip("\n")


def main():
    entradas = sorted(
        f for f in os.listdir(PASTA_TESTES)
        if f.startswith("in") and f[2:].isdigit()
    )

    passou = 0
    for nome_in in entradas:
        num = nome_in[2:]
        nome_out = "out" + num
        caminho_in = os.path.join(PASTA_TESTES, nome_in)
        caminho_out = os.path.join(PASTA_TESTES, nome_out)
        if not os.path.exists(caminho_out):
            continue

        with open(caminho_in, "rb") as f:
            entrada = f.read()
        with open(caminho_out, encoding="utf-8") as f:
            esperado = f.read()

        proc = subprocess.run(
            [sys.executable, INTERP],
            input=entrada,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
        )
        obtido = proc.stdout.decode("utf-8", errors="replace")

        ok = normaliza(obtido) == normaliza(esperado)
        passou += ok
        marca = "PASS" if ok else "FAIL"
        print(f"  [{marca}] {nome_in}")
        if not ok:
            print(f"         esperado: {normaliza(esperado)!r}")
            print(f"         obtido:   {normaliza(obtido)!r}")

    print(f"\nResultado: {passou}/{len(entradas)} testes passaram")


if __name__ == "__main__":
    main()
