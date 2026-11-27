from __future__ import annotations
import ply.yacc as yacc
from lexico import AnalisadorLexico
from arvore_ast import *

# ---------- SINTÁTICO (reconhecedor) ----------

class AnalisadorSintatico:

    tokens = AnalisadorLexico.tokens

    start = 'programa'

    # da menor para a maior precedência
    precedence = (
        ('left', 'OR_LOGICO'),
        ('left', 'AND_LOGICO'),
        ('nonassoc', 'IGUAL', 'DIFERENTE'),
        ('nonassoc', 'MENOR', 'MENOR_IGUAL', 'MAIOR', 'MAIOR_IGUAL'),
        ('left', 'MAIS', 'MENOS'),
        ('left', 'ASTERISCO', 'DIV'),
        ('right', 'MENOS_UNARIO', 'NOT_LOGICO'),
    )

    def __init__(self) -> None:
        self.lexico = AnalisadorLexico()
        self.parser = yacc.yacc(module=self, debug=True, write_tables=False)
        self.erro = False

    # ---------- programa ----------

    def p_programa(self, p) -> None:
        'programa : PROGRAM ID ABRE_CHAVE declaracoes_variaveis declaracoes_funcoes comandos FECHA_CHAVE'
        p[0] = Programa(nome=p[2], variaveis=p[4], funcoes=p[5], comandos=p[6], linha=p.lineno(2))

    # ---------- declarações de variáveis ----------

    def p_declaracoes_variaveis(self, p) -> None:
        '''declaracoes_variaveis : declaracoes_variaveis declaracao_variavel
                                 | vazio'''
        if len(p) == 3:
            p[1].append(p[2])
            p[0] = p[1]
        else: 
            p[0] = []

    def p_declaracao_variavel(self, p) -> None:
        'declaracao_variavel : tipo ID PONTO_VIRGULA'
        p[0] = Vari(tipo=p[1], nome=p[2], linha=p.lineno(2))

    def p_tipo(self, p) -> None:
        '''tipo : INT
                | BOOL'''
        p[0] = p[1]

    # ---------- declarações de funções ----------

    def p_declaracoes_funcoes(self, p) -> None:
        '''declaracoes_funcoes : declaracoes_funcoes declaracao_funcao
                               | vazio'''
        if len(p) == 3:
            p[1].append(p[2])
            p[0] = p[1]
        else: 
            p[0] = []

    def p_declaracao_funcao(self, p) -> None:
        'declaracao_funcao : FUN ID ABRE_PAREN parametros FECHA_PAREN SETA tipo_retorno ABRE_CHAVE declaracoes_variaveis comandos FECHA_CHAVE'
        p[0] = Func(nome=p[2], retorno=p[7], variaveis=p[9], parametros=p[4], comandos=p[10], linha=p.lineno(1))

    def p_parametros(self, p) -> None:
        '''parametros : lista_parametros
                      | vazio'''
        p[0] = p[1]

    def p_lista_parametros(self, p) -> None:
        '''lista_parametros : lista_parametros VIRGULA parametro
                            | parametro'''
        if len(p) == 4:
            p[1].append(p[3])
            p[0] = p[1]
        else:
            p[0] = [p[1]]

    def p_parametro(self, p) -> None:
        'parametro : tipo ID'
        p[0] = Param(tipo=p[1], nome=p[2], linha=p.lineno(2))

    def p_tipo_retorno(self, p) -> None:
        '''tipo_retorno : INT
                        | BOOL
                        | VOID'''
        p[0] = p[1]

    # ---------- comandos ----------

    def p_comandos(self, p) -> None:
        '''comandos : comandos comando
                    | vazio'''
        if len(p) == 3:          # comandos comando
            p[1].append(p[2])    # pega a lista que já existe e acrescenta o novo
            p[0] = p[1]
        else:                    # vazio
            p[0] = []            # começa uma lista vazia

    def p_comando(self, p) -> None:
        '''comando : atribuicao
                   | condicional
                   | repeticao
                   | retorno
                   | leitura
                   | escrita
                   | chamada_comando'''
        p[0] = p[1]

    def p_comando_erro(self, p) -> None:
        'comando : error PONTO_VIRGULA'
        pass

    def p_atribuicao(self, p) -> None:
        'atribuicao : ID ATRIB expressao PONTO_VIRGULA'
        p[0] = Atrib(variavel=Id(nome=p[1], linha=p.lineno(1)), expressao=p[3], linha=p.lineno(1))

    def p_condicional(self, p) -> None:
        '''condicional : IF ABRE_PAREN expressao FECHA_PAREN bloco
                       | IF ABRE_PAREN expressao FECHA_PAREN bloco ELSE bloco'''
        if len(p) == 8:
            senao = p[7]
        else:
            senao = []
        p[0] = If(condicao=p[3], entao=p[5], senao=senao, linha=p.lineno(1))

    def p_repeticao(self, p) -> None:
        'repeticao : WHILE ABRE_PAREN expressao FECHA_PAREN bloco'
        p[0] = While(condicao=p[3], corpo=p[5], linha=p.lineno(1))

    def p_bloco(self, p) -> None:
        'bloco : ABRE_CHAVE comandos FECHA_CHAVE'
        p[0] = p[2]

    def p_retorno(self, p) -> None:
        'retorno : RETURN expressao PONTO_VIRGULA'
        p[0] = Return(expressao=p[2], linha=p.lineno(1))

    def p_leitura(self, p) -> None:
        'leitura : READ ABRE_PAREN lista_identificadores FECHA_PAREN PONTO_VIRGULA'
        p[0] = Read(leitura=p[3], linha=p.lineno(1))

    def p_lista_identificadores(self, p) -> None:
        '''lista_identificadores : lista_identificadores VIRGULA ID
                                 | ID'''
        if len(p) == 4:
            novo = Id(nome=p[3], linha=p.lineno(3))
            p[1].append(novo)
            p[0] = p[1]
        else:
            primeiro = Id(nome=p[1], linha=p.lineno(1))
            p[0] = [primeiro]

    def p_escrita(self, p) -> None:
        'escrita : PRINT ABRE_PAREN lista_expressoes FECHA_PAREN PONTO_VIRGULA'
        p[0] = Print(escrita=p[3], linha=p.lineno(1))

    def p_lista_expressoes(self, p) -> None:
        '''lista_expressoes : lista_expressoes VIRGULA expressao
                            | expressao'''
        if len(p) == 4:
            p[1].append(p[3])
            p[0] = p[1]
        else:
            p[0] = [p[1]]

    def p_chamada_comando(self, p) -> None:
        'chamada_comando : chamada PONTO_VIRGULA'
        p[0] = ChamadaCmd(chamada=p[1], linha=p[1].linha)

    def p_chamada(self, p) -> None:
        'chamada : ID ABRE_PAREN argumentos FECHA_PAREN'
        p[0] = Chamada(nome=p[1], argumentos=p[3], linha=p.lineno(1))

    def p_argumentos(self, p) -> None:
        '''argumentos : lista_expressoes
                      | vazio'''
        p[0] = p[1]

    # ---------- expressões ----------

    def p_expressao_binaria(self, p) -> None:
        '''expressao : expressao OR_LOGICO expressao
                     | expressao AND_LOGICO expressao
                     | expressao IGUAL expressao
                     | expressao DIFERENTE expressao
                     | expressao MENOR expressao
                     | expressao MENOR_IGUAL expressao
                     | expressao MAIOR expressao
                     | expressao MAIOR_IGUAL expressao
                     | expressao MAIS expressao
                     | expressao MENOS expressao
                     | expressao ASTERISCO expressao
                     | expressao DIV expressao'''
        p[0] = Binaria(operador=p[2], esquerda=p[1], direita=p[3], linha=p.lineno(2))

    def p_expressao_menos_unario(self, p) -> None:
        'expressao : MENOS expressao %prec MENOS_UNARIO'
        p[0] = Unaria(operador=p[1], expressao=p[2], linha=p.lineno(1))

    def p_expressao_not(self, p) -> None:
        'expressao : NOT_LOGICO expressao'
        p[0] = Unaria(operador=p[1], expressao=p[2], linha=p.lineno(1))

    def p_expressao_numero(self, p) -> None:
        'expressao : NUM'
        p[0] = Numero(valor=p[1], linha=p.lineno(1))

    def p_expressao_booleano(self, p) -> None:
        '''expressao : TRUE
                     | FALSE'''
        if p[1] == 'true':
            valor = True
        else:
            valor = False
        p[0] = Booleano(valor=valor, linha=p.lineno(1))

    def p_expressao_identificador(self, p) -> None:
        'expressao : ID'
        p[0] = Id(nome=p[1], linha=p.lineno(1))

    def p_expressao_chamada(self, p) -> None:
        'expressao : chamada'
        p[0] = p[1]

    def p_expressao_parenteses(self, p) -> None:
        'expressao : ABRE_PAREN expressao FECHA_PAREN'
        p[0] = p[2]

    # ---------- auxiliares ----------

    def p_vazio(self, p) -> None:
        'vazio :'
        p[0] = []

    def p_error(self, p) -> None:
        self.erro = True
        if p is None:
            print("ERRO sintático - fim de arquivo inesperado")
        else:
            print(f"ERRO sintático - token inesperado '{p.value}' na linha {p.lineno}")

    def parse(self, data: str) -> Programa | None:
        self.erro = False
        self.lexico.input(data)
        arvore = self.parser.parse(lexer=self.lexico)
        if self.erro or self.lexico.tem_erro:
            return None
        return arvore
