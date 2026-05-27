

class token():
    def __init__(self, tipo, valor, linha, coluna):
        self.tipo = tipo
        self.valor = valor
        self.linha = linha
        self.coluna = coluna


def separar_linha(linha):
    partes = []
    atual = ""
    dentro_aspas = False

    for caractere in linha:
        if caractere == "'":
            dentro_aspas = not dentro_aspas
            continue
        if caractere == "," and not dentro_aspas :
            partes.append(atual.strip())
            atual = ""
        else:
            atual += caractere

    partes.append(atual.strip())
    return partes



erros = []

def registrar_erro(vetor, pos, esperado):
    if pos < len(vetor):
        t = vetor[pos]
        msg = (f"ERRO SINTÁTICO | Linha {t.linha}, Coluna {t.coluna} "
               f"| Encontrado: '{t.valor}' (tipo: {t.tipo}) "
               f"| Esperado: {esperado}")
    else:
        msg = f"ERRO SINTÁTICO | Fim inesperado do arquivo | Esperado: {esperado}"
    erros.append(msg)
    print(msg)

def recuperar(vetor, pos):
    
    while pos < len(vetor):
        if vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == ";":
            return pos + 1
        pos += 1
    return pos


def termo(vetor, pos):
    if pos >= len(vetor):
        registrar_erro(vetor, pos, "expressão")
        return pos

    t = vetor[pos]

    if t.tipo in ("NUM_INT", "NUM_FLOAT", "STRING_LITERAL"):
        return pos + 1

    elif t.tipo == "ID":
        pos += 1
        # acesso a vetor: a[expr]
        if pos < len(vetor) and vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == "[":
            pos += 1
            pos = expressao(vetor, pos)
            if pos < len(vetor) and vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == "]":
                pos += 1
            else:
                registrar_erro(vetor, pos, "']'")
                pos = recuperar(vetor, pos)
        return pos

    elif t.tipo == "DELIMITADORES" and t.valor == "(":
        pos += 1
        pos = expressao(vetor, pos)
        if pos < len(vetor) and vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == ")":
            return pos + 1
        else:
            registrar_erro(vetor, pos, "')'")
            return recuperar(vetor, pos)

    else:
        registrar_erro(vetor, pos, "valor, identificador ou '('")
        return recuperar(vetor, pos)

def expressao(vetor, pos):
    pos = termo(vetor, pos)
    while pos < len(vetor) and vetor[pos].tipo in ("OPERADORES", "LOGICOS"):
        pos += 1        # consome operador
        pos = termo(vetor, pos)
    return pos


def declaracao(vetor, pos):
    pos += 1    # consome o tipo (int / float / string)

    if pos >= len(vetor) or vetor[pos].tipo != "ID":
        registrar_erro(vetor, pos, "identificador após tipo")
        return recuperar(vetor, pos)
    pos += 1    # consome ID

    # vírgula: int a, b, c;
    while pos < len(vetor) and vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == ",":
        pos += 1    # consome ','
        if pos >= len(vetor) or vetor[pos].tipo != "ID":
            registrar_erro(vetor, pos, "identificador após ','")
            return recuperar(vetor, pos)
        pos += 1    # consome ID

    # atribuição: int a = expr;
    if pos < len(vetor) and vetor[pos].tipo == "ATRIBUICAO":
        pos += 1    # consome '='
        pos = expressao(vetor, pos)

    # ';' obrigatório
    if pos < len(vetor) and vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == ";":
        return pos + 1
    else:
        registrar_erro(vetor, pos, "';'")
        return recuperar(vetor, pos)




def atribuicao(vetor, pos):
    pos += 1    # consome ID

    if pos < len(vetor) and vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == "[":
        pos += 1
        pos = expressao(vetor, pos)
        if pos < len(vetor) and vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == "]":
            pos += 1
        else:
            registrar_erro(vetor, pos, "']'")
            return recuperar(vetor, pos)

    # '=' obrigatório
    if pos >= len(vetor) or vetor[pos].tipo != "ATRIBUICAO":
        registrar_erro(vetor, pos, "'='")
        return recuperar(vetor, pos)
    pos += 1    # consome '='

    pos = expressao(vetor, pos)

    # ';' obrigatório
    if pos < len(vetor) and vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == ";":
        return pos + 1
    else:
        registrar_erro(vetor, pos, "';'")
        return recuperar(vetor, pos)




def condicional(vetor, pos):
    pos += 1    # consome 'if'

    if pos >= len(vetor) or not (vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == "("):
        registrar_erro(vetor, pos, "'('")
        return recuperar(vetor, pos)
    pos += 1    # consome '('

    pos = expressao(vetor, pos)

    if pos >= len(vetor) or not (vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == ")"):
        registrar_erro(vetor, pos, "')'")
        return recuperar(vetor, pos)
    pos += 1    # consome ')'

    if pos >= len(vetor) or not (vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == "{"):
        registrar_erro(vetor, pos, "'{'")
        return recuperar(vetor, pos)
    pos += 1    # consome '{'

    return pos


def repeticao(vetor, pos):
    tipo_laco = vetor[pos].valor
    pos += 1    # consome 'while' ou 'for'

    if pos >= len(vetor) or not (vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == "("):
        registrar_erro(vetor, pos, "'('")
        return recuperar(vetor, pos)
    pos += 1    # consome '('

    if tipo_laco == "while":
        pos = expressao(vetor, pos)

    else:  # for
        # 
        if pos < len(vetor) and not (vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == ";"):
            t = vetor[pos]
            if t.tipo == "PALAVRA_CHAVE" and t.valor in ("int", "float", "string", "double"):
                pos += 1    # consome tipo
                if pos < len(vetor) and vetor[pos].tipo == "ID":
                    pos += 1
                if pos < len(vetor) and vetor[pos].tipo == "ATRIBUICAO":
                    pos += 1
                    pos = expressao(vetor, pos)
            elif t.tipo == "ID":
                pos += 1
                if pos < len(vetor) and vetor[pos].tipo == "ATRIBUICAO":
                    pos += 1
                    pos = expressao(vetor, pos)

        if pos >= len(vetor) or not (vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == ";"):
            registrar_erro(vetor, pos, "';' após init do for")
            return recuperar(vetor, pos)
        pos += 1    # consome ';'

        
        if pos < len(vetor) and not (vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == ";"):
            pos = expressao(vetor, pos)

        if pos >= len(vetor) or not (vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == ";"):
            registrar_erro(vetor, pos, "';' após condição do for")
            return recuperar(vetor, pos)
        pos += 1    # consome ';'

        if pos < len(vetor) and not (vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == ")"):
            pos = expressao(vetor, pos)

    if pos >= len(vetor) or not (vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == ")"):
        registrar_erro(vetor, pos, "')'")
        return recuperar(vetor, pos)
    pos += 1    # consome ')'

    if pos >= len(vetor) or not (vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == "{"):
        registrar_erro(vetor, pos, "'{'")
        return recuperar(vetor, pos)
    pos += 1    # consome '{'

    return pos



def validacao(vetor):
    pos = 0

    while pos < len(vetor):
        tipo_atual  = vetor[pos].tipo
        valor_atual = vetor[pos].valor

        prox_tipo  = vetor[pos + 1].tipo  if pos + 1 < len(vetor) else None
        prox_valor = vetor[pos + 1].valor if pos + 1 < len(vetor) else None

        if tipo_atual == "PALAVRA_CHAVE":

            # declaração: int a  /  int a, b, c  /  int a = ....
            if valor_atual in ("int", "float", "string", "double") and prox_tipo == "ID":
                pos = declaracao(vetor, pos)

            # declaração com atribuição 
            elif valor_atual in ("int", "float", "string", "double") and prox_tipo == "ATRIBUICAO":
                pos = declaracao(vetor, pos)

            # tipo seguido de delimitado
            elif valor_atual in ("int", "float", "string", "double") and prox_tipo == "DELIMITADORES":
                if prox_valor == ";":
                    registrar_erro(vetor, pos, "identificador após tipo")
                    pos = recuperar(vetor, pos)
                elif prox_valor == ",":
                    registrar_erro(vetor, pos, "identificador após tipo")
                    pos = recuperar(vetor, pos)
                elif prox_valor in ("[", "]"):
                    registrar_erro(vetor, pos, "identificador após tipo")
                    pos = recuperar(vetor, pos)
                else:
                    registrar_erro(vetor, pos, "identificador após tipo")
                    pos = recuperar(vetor, pos)

            #tipo seguido de operador: erro
            elif valor_atual in ("int", "float", "string", "double") and prox_tipo == "OPERADORES":
                registrar_erro(vetor, pos, "identificador após tipo")
                pos = recuperar(vetor, pos)

            # --- repetição: for / while ---
            elif valor_atual in ("for", "while") and prox_tipo == "DELIMITADORES":
                pos = repeticao(vetor, pos)

            # --- condicional: if ---
            elif valor_atual == "if" and prox_tipo == "DELIMITADORES":
                pos = condicional(vetor, pos)

            # --- else ---
            elif valor_atual == "else":
                pos += 1    # consome 'else'
                if pos < len(vetor) and vetor[pos].tipo == "PALAVRA_CHAVE" and vetor[pos].valor == "if":
                    pos = condicional(vetor, pos)   # else if
                elif pos < len(vetor) and vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == "{":
                    pos += 1    # consome '{'
                else:
                    registrar_erro(vetor, pos, "'{' ou 'if' após 'else'")
                    pos = recuperar(vetor, pos)

            # --- return ---
            elif valor_atual == "return":
                pos += 1    # consome 'return'
                if pos < len(vetor) and not (vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == ";"):
                    pos = expressao(vetor, pos)
                if pos < len(vetor) and vetor[pos].tipo == "DELIMITADORES" and vetor[pos].valor == ";":
                    pos += 1
                else:
                    registrar_erro(vetor, pos, "';'")
                    pos = recuperar(vetor, pos)

            else:
                registrar_erro(vetor, pos, "instrução válida")
                pos = recuperar(vetor, pos)

        elif tipo_atual == "ID":
            pos = atribuicao(vetor, pos)

        elif tipo_atual == "DELIMITADORES" and valor_atual in ("{", "}"):
            pos += 1    # abre/fecha bloco

        else:
            registrar_erro(vetor, pos, "início de instrução")
            pos = recuperar(vetor, pos)

    if not erros:
        print("\nAnálise sintática concluída com SUCESSO!")


def main():
    tokens = []
    pos_anterior = 0
    try:
        with open("tokens.txt", "r") as arquivo:
            for linha in arquivo:
                linha = linha.strip().replace("(", "").replace(")", "")
                partes = separar_linha(linha)
                tipo, valor, linha_num, coluna_num = partes
                tokens.append(token(tipo, valor, int(linha_num), int(coluna_num)))
                print(f"Token: {tipo}, Valor: {valor}, Linha: {linha_num}, Coluna: {coluna_num}")

    except Exception as e:
        print(f"Erro: {e}")
        return
    validacao(tokens)


if __name__ == "__main__":
    main()