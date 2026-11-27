from __future__ import annotations
import sys
from lexico import AnalisadorLexico
from sintatico import AnalisadorSintatico
from semantico import AnalisadorSemantico
from mepa import GeradorMepa
from arvore_ast import Programa, print_ast
from tabela_simbolos import Simbolo


USO = "Uso: python coda.py <programa> [saida.mepa] [--tokens | --ast | --tabela]"
OPCOES = ('--tokens', '--ast', '--tabela')


# ---------- ETAPAS ----------

def analisar(fonte: str) -> tuple[Programa | None, AnalisadorSemantico | None]:
    parser = AnalisadorSintatico()
    arvore = parser.parse(fonte)
    if arvore is None:
        print("Programa rejeitado (erro léxico ou sintático)")
        return None, None

    semantico = AnalisadorSemantico()
    semantico.analisar(arvore)
    return arvore, semantico


def mostra_erros(semantico: AnalisadorSemantico) -> bool:
    if not semantico.erros:
        return True
    for linha, mensagem in sorted(semantico.erros):
        print(f"ERRO semântico - {mensagem} na linha {linha}")
    print("Programa rejeitado")
    return False


def compilar(fonte: str) -> str | None:
    arvore, semantico = analisar(fonte)
    if arvore is None or not mostra_erros(semantico):
        return None

    gerador = GeradorMepa()
    return gerador.gerar(arvore)


# ---------- OPÇÕES PARA VER CADA ETAPA ----------

def mostra_tokens(fonte: str) -> bool:
    lexico = AnalisadorLexico()
    lexico.input(fonte)
    while True:
        token = lexico.token()
        if token is None:
            break
        print(f"Linha {token.lineno}: {token.type} ({token.value!r})")
    return not lexico.tem_erro


def simbolos_declarados(arvore: Programa) -> list[Simbolo]:
    simbolos = [variavel.simbolo for variavel in arvore.variaveis]
    for funcao in arvore.funcoes:
        simbolos.append(funcao.simbolo)
        simbolos += [parametro.simbolo for parametro in funcao.parametros]
        simbolos += [variavel.simbolo for variavel in funcao.variaveis]
    return [s for s in simbolos if s is not None]


def mostra_tabela(arvore: Programa) -> None:
    simbolos = simbolos_declarados(arvore)
    largura = max([len('nome')] + [len(s.nome) for s in simbolos]) + 2
    print(f"{'nome':<{largura}}{'categoria':<11}{'tipo':<6}{'nível':<7}{'endereço':<10}parâmetros")
    for s in simbolos:
        endereco = '-' if s.endereco is None else s.endereco
        parametros = ', '.join(s.parametros) if s.categoria == 'fun' else ''
        print(f"{s.nome:<{largura}}{s.categoria:<11}{s.tipo:<6}{s.nivel:<7}{endereco!s:<10}{parametros}")


# ---------- PROGRAMA PRINCIPAL ----------

def main() -> None:
    argumentos = sys.argv[1:]
    opcoes = [a for a in argumentos if a.startswith('--')]
    arquivos = [a for a in argumentos if not a.startswith('--')]

    if not arquivos or len(arquivos) > 2 or len(opcoes) > 1 or any(o not in OPCOES for o in opcoes):
        print(USO)
        sys.exit(1)

    caminho_fonte = arquivos[0]
    try:
        with open(caminho_fonte, encoding='utf-8') as arquivo:
            fonte = arquivo.read()
    except FileNotFoundError:
        print(f"Arquivo não encontrado: {caminho_fonte}")
        sys.exit(1)

    opcao = opcoes[0] if opcoes else None

    if opcao == '--tokens':
        if not mostra_tokens(fonte):
            sys.exit(1)
        return

    if opcao in ('--ast', '--tabela'):
        arvore, semantico = analisar(fonte)
        if arvore is None:
            sys.exit(1)
        if opcao == '--ast':
            print_ast(arvore)
        else:
            mostra_tabela(arvore)
        if not mostra_erros(semantico):
            sys.exit(1)
        print("Programa aceito")
        return

    codigo = compilar(fonte)
    if codigo is None:
        sys.exit(1)

    if len(arquivos) > 1:
        caminho_saida = arquivos[1]
        with open(caminho_saida, 'w', encoding='utf-8') as saida:
            saida.write(codigo + '\n')
        print(f"Código MEPA gravado em {caminho_saida}")
    else:
        print(codigo)


if __name__ == '__main__':
    main()
