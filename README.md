# Sistema de Cadastro de Biblioteca

Aplicação de linha de comando em Python para cadastrar e consultar livros,
registrar empréstimos e devoluções e manter o acervo salvo em JSON.

## Requisitos

- Python 3.10 ou superior
- Nenhuma biblioteca externa

## Como executar

Abra a pasta do projeto no VS Code, selecione um interpretador Python e execute
`biblioteca.py` pelo botão **Run Python File** ou pelo terminal:

```powershell
py biblioteca.py
```

O programa cria e atualiza `livros.json` na pasta do projeto. Cada livro tem um
ID, título, autor, ano de publicação e disponibilidade. O ID permite selecionar
o registro correto mesmo quando há livros com o mesmo título.

## Funcionalidades

- Cadastro de livros, sem limite de quantidade
- Listagem do acervo e busca parcial por título ou autor
- Empréstimo e devolução usando o ID do livro
- Contagem de livros disponíveis e emprestados
- Ordenação por título ou ano de publicação
- Remoção de livros com confirmação
- Salvamento automático em JSON após alterações

## Testes

Execute os testes automatizados pela raiz do projeto:

```powershell
py -m unittest -v
```
