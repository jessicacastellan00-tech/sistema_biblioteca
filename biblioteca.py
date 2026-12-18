import json
from pathlib import Path


ARQUIVO_DADOS = Path(__file__).with_name("livros.json")
livros = []


def carregar_livros():
    """Carrega o acervo salvo e valida os dados básicos de cada livro."""
    global livros

    if not ARQUIVO_DADOS.exists():
        livros = []
        return

    try:
        with ARQUIVO_DADOS.open("r", encoding="utf-8") as arquivo:
            dados = json.load(arquivo)
    except json.JSONDecodeError as erro:
        raise ValueError(
            f"O arquivo {ARQUIVO_DADOS.name} contém JSON inválido."
        ) from erro

    if not isinstance(dados, list):
        raise ValueError("O arquivo de dados deve conter uma lista de livros.")

    ids_encontrados = set()
    for posicao, livro in enumerate(dados, start=1):
        if not isinstance(livro, dict):
            raise ValueError(f"O registro {posicao} não é um objeto de livro.")

        identificador = livro.get("id")
        if (
            not isinstance(identificador, int)
            or isinstance(identificador, bool)
            or identificador <= 0
        ):
            raise ValueError(f"O registro {posicao} tem um ID inválido.")
        if identificador in ids_encontrados:
            raise ValueError(f"O ID {identificador} está repetido no arquivo.")
        ids_encontrados.add(identificador)

        if not isinstance(livro.get("titulo"), str) or not livro["titulo"].strip():
            raise ValueError(f"O registro {posicao} tem um título inválido.")
        if not isinstance(livro.get("autor"), str) or not livro["autor"].strip():
            raise ValueError(f"O registro {posicao} tem um autor inválido.")
        if (
            not isinstance(livro.get("ano"), int)
            or isinstance(livro.get("ano"), bool)
            or livro["ano"] <= 0
        ):
            raise ValueError(f"O registro {posicao} tem um ano inválido.")
        if livro.get("disponivel") not in ("Sim", "Não"):
            raise ValueError(
                f"O registro {posicao} deve ter disponibilidade 'Sim' ou 'Não'."
            )

    livros = dados


def salvar_livros():
    """Salva o acervo atual em formato JSON."""
    with ARQUIVO_DADOS.open("w", encoding="utf-8") as arquivo:
        json.dump(livros, arquivo, ensure_ascii=False, indent=4)
        arquivo.write("\n")


def salvar_alteracoes():
    try:
        salvar_livros()
    except OSError as erro:
        print(f"Não foi possível salvar as alterações: {erro}")


def ler_texto_obrigatorio(mensagem):
    while True:
        texto = input(mensagem).strip()
        if texto:
            return texto
        print("Este campo não pode ficar vazio.")


def ler_ano():
    while True:
        entrada = input("Ano de publicação: ").strip()
        try:
            ano = int(entrada)
        except ValueError:
            print("Digite um ano usando números inteiros.")
            continue

        if ano > 0:
            return ano
        print("O ano deve ser maior que zero.")


def proximo_id():
    return max((livro["id"] for livro in livros), default=0) + 1


def cadastrar_livro():
    titulo = ler_texto_obrigatorio("Título: ")
    autor = ler_texto_obrigatorio("Autor: ")
    ano = ler_ano()

    livro = {
        "id": proximo_id(),
        "titulo": titulo,
        "autor": autor,
        "ano": ano,
        "disponivel": "Sim",
    }
    livros.append(livro)
    salvar_alteracoes()
    print(f"Livro '{titulo}' cadastrado com sucesso. ID: {livro['id']}.")


def listar_livros(livros_para_listar=None):
    acervo = livros if livros_para_listar is None else livros_para_listar
    if not acervo:
        print("Nenhum livro encontrado.")
        return

    for livro in acervo:
        print(
            f"ID: {livro['id']} | Título: {livro['titulo']} | "
            f"Autor: {livro['autor']} | Ano: {livro['ano']} | "
            f"Disponível: {livro['disponivel']}"
        )


def buscar_livros():
    print("\nBuscar por:")
    print("1. Título")
    print("2. Autor")
    opcao = input("Escolha uma opção: ").strip()

    if opcao == "1":
        campo = "titulo"
        termo = ler_texto_obrigatorio("Digite o título ou parte dele: ")
    elif opcao == "2":
        campo = "autor"
        termo = ler_texto_obrigatorio("Digite o autor ou parte do nome: ")
    else:
        print("Opção de busca inválida.")
        return

    resultados = [
        livro for livro in livros if termo.casefold() in livro[campo].casefold()
    ]
    if resultados:
        listar_livros(resultados)
    else:
        print("Nenhum livro corresponde à busca.")


def buscar_livro_por_id(identificador):
    for livro in livros:
        if livro["id"] == identificador:
            return livro
    return None


def ler_id():
    entrada = input("Digite o ID do livro: ").strip()
    try:
        identificador = int(entrada)
    except ValueError:
        print("O ID deve ser um número inteiro.")
        return None

    if identificador <= 0:
        print("O ID deve ser maior que zero.")
        return None
    return identificador


def emprestar_livro():
    identificador = ler_id()
    if identificador is None:
        return

    livro = buscar_livro_por_id(identificador)
    if livro is None:
        print("Livro não encontrado.")
    elif livro["disponivel"] == "Não":
        print("Este livro já está emprestado.")
    else:
        livro["disponivel"] = "Não"
        salvar_alteracoes()
        print(f"Empréstimo do livro '{livro['titulo']}' registrado.")


def devolver_livro():
    identificador = ler_id()
    if identificador is None:
        return

    livro = buscar_livro_por_id(identificador)
    if livro is None:
        print("Livro não encontrado.")
    elif livro["disponivel"] == "Sim":
        print("Este livro já está disponível.")
    else:
        livro["disponivel"] = "Sim"
        salvar_alteracoes()
        print(f"Devolução do livro '{livro['titulo']}' registrada.")


def mostrar_contador():
    total = len(livros)
    disponiveis = sum(1 for livro in livros if livro["disponivel"] == "Sim")
    emprestados = total - disponiveis
    print(
        f"Total: {total} | Disponíveis: {disponiveis} | "
        f"Emprestados: {emprestados}"
    )


def ordenar_livros():
    print("\nOrdenar por:")
    print("1. Título (A-Z)")
    print("2. Ano de publicação (mais antigo primeiro)")
    opcao = input("Escolha uma opção: ").strip()

    if opcao == "1":
        acervo_ordenado = sorted(livros, key=lambda livro: livro["titulo"].casefold())
    elif opcao == "2":
        acervo_ordenado = sorted(livros, key=lambda livro: livro["ano"])
    else:
        print("Opção de ordenação inválida.")
        return

    listar_livros(acervo_ordenado)


def remover_livro():
    identificador = ler_id()
    if identificador is None:
        return

    livro = buscar_livro_por_id(identificador)
    if livro is None:
        print("Livro não encontrado.")
        return

    confirmacao = input(
        f"Confirma a remoção de '{livro['titulo']}'? (s/n): "
    ).strip().casefold()
    if confirmacao == "s":
        livros.remove(livro)
        salvar_alteracoes()
        print("Livro removido do acervo.")
    else:
        print("Remoção cancelada.")


def exibir_menu():
    print("\n=== Sistema de Cadastro de Biblioteca ===")
    print("1. Cadastrar livro")
    print("2. Listar livros")
    print("3. Buscar livro por título ou autor")
    print("4. Emprestar livro")
    print("5. Devolver livro")
    print("6. Mostrar contador do acervo")
    print("7. Ordenar livros")
    print("8. Remover livro")
    print("0. Sair")


def main():
    try:
        carregar_livros()
    except (OSError, ValueError) as erro:
        print(f"Não foi possível carregar o acervo: {erro}")
        return

    while True:
        exibir_menu()
        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            cadastrar_livro()
        elif opcao == "2":
            listar_livros()
        elif opcao == "3":
            buscar_livros()
        elif opcao == "4":
            emprestar_livro()
        elif opcao == "5":
            devolver_livro()
        elif opcao == "6":
            mostrar_contador()
        elif opcao == "7":
            ordenar_livros()
        elif opcao == "8":
            remover_livro()
        elif opcao == "0":
            print("Programa encerrado.")
            break
        else:
            print("Opção inválida. Escolha um número do menu.")


if __name__ == "__main__":
    main()
