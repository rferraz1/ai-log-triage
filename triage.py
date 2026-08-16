#!/usr/bin/env python3
"""
Le um arquivo de log (build/CI/aplicacao) e usa a API da Claude pra
triagem: causa provavel, severidade e sugestao de correcao.
"""
import argparse
import os
import sys

import anthropic

MODELO = "claude-sonnet-5"

SYSTEM_PROMPT = """Voce e um engenheiro de DevOps senior fazendo triagem de log de erro.

Dado um trecho de log (build, CI/CD, ou aplicacao em producao), responda em portugues, em markdown, com exatamente essa estrutura:

## Causa provavel
(1-3 frases, direto ao ponto)

## Severidade
(Baixa / Media / Alta / Critica, com uma linha justificando)

## Sugestao de correcao
(passos concretos e acionaveis, nao genericos)

## Confianca
(Alta / Media / Baixa - o quanto o log tem informacao suficiente pra ter certeza do diagnostico)

Se o log nao tiver informacao suficiente pra diagnosticar com confianca, diga isso explicitamente na secao de Confianca e liste que informacao adicional ajudaria."""


def triar_log(texto_log: str) -> str:
    api_key = os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print("Erro: variavel de ambiente ANTHROPIC_API_KEY nao encontrada.", file=sys.stderr)
        sys.exit(1)

    cliente = anthropic.Anthropic(api_key=api_key)

    resposta = cliente.messages.create(
        model=MODELO,
        max_tokens=800,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Log:\n\n```\n{texto_log}\n```"}],
    )

    blocos_texto = [bloco.text for bloco in resposta.content if bloco.type == "text"]
    return "\n".join(blocos_texto)


def main():
    parser = argparse.ArgumentParser(description="Triagem de log de erro usando IA (Claude).")
    parser.add_argument("log_path", help="Caminho pro arquivo de log a analisar")
    args = parser.parse_args()

    if not os.path.isfile(args.log_path):
        print(f"Arquivo nao encontrado: {args.log_path}", file=sys.stderr)
        sys.exit(1)

    with open(args.log_path, "r", encoding="utf-8", errors="ignore") as f:
        texto_log = f.read()

    print(f"Analisando '{args.log_path}' ({len(texto_log)} caracteres)...\n", file=sys.stderr)
    diagnostico = triar_log(texto_log)
    print(diagnostico)


if __name__ == "__main__":
    main()
