import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import biblioteca


class BibliotecaTests(unittest.TestCase):
    def setUp(self):
        self.diretorio_temporario = tempfile.TemporaryDirectory()
        self.arquivo_original = biblioteca.ARQUIVO_DADOS
        biblioteca.ARQUIVO_DADOS = (
            Path(self.diretorio_temporario.name) / "livros.json"
        )
        biblioteca.livros = []
        self.addCleanup(self.restaurar_estado)

    def restaurar_estado(self):
        biblioteca.ARQUIVO_DADOS = self.arquivo_original
        biblioteca.livros = []
        self.diretorio_temporario.cleanup()

    def test_inicia_com_acervo_vazio_quando_arquivo_nao_existe(self):
        biblioteca.carregar_livros()
        self.assertEqual(biblioteca.livros, [])

    def test_cadastra_pelo_menos_cinco_livros_e_salva_no_json(self):
        respostas = []
        for numero in range(1, 6):
            respostas.extend([f"Livro {numero}", f"Autor {numero}", str(2000 + numero)])

        with patch("builtins.input", side_effect=respostas):
            for _ in range(5):
                biblioteca.cadastrar_livro()

        self.assertEqual(len(biblioteca.livros), 5)
        self.assertEqual(
            [livro["id"] for livro in biblioteca.livros],
            [1, 2, 3, 4, 5],
        )
        with biblioteca.ARQUIVO_DADOS.open("r", encoding="utf-8") as arquivo:
            dados_salvos = json.load(arquivo)
        self.assertEqual(len(dados_salvos), 5)

    def test_empresta_devolve_e_persiste_a_disponibilidade(self):
        biblioteca.livros = [
            {
                "id": 1,
                "titulo": "Dom Casmurro",
                "autor": "Machado de Assis",
                "ano": 1899,
                "disponivel": "Sim",
            }
        ]

        with patch("builtins.input", return_value="1"):
            biblioteca.emprestar_livro()
        self.assertEqual(biblioteca.livros[0]["disponivel"], "Não")

        with patch("builtins.input", return_value="1"):
            biblioteca.devolver_livro()
        self.assertEqual(biblioteca.livros[0]["disponivel"], "Sim")

        with biblioteca.ARQUIVO_DADOS.open("r", encoding="utf-8") as arquivo:
            dados_salvos = json.load(arquivo)
        self.assertEqual(dados_salvos[0]["disponivel"], "Sim")

    def test_rejeita_json_invalido_sem_apagar_o_estado(self):
        biblioteca.livros = [{"id": 99}]
        biblioteca.ARQUIVO_DADOS.write_text("{", encoding="utf-8")

        with self.assertRaisesRegex(ValueError, "JSON inválido"):
            biblioteca.carregar_livros()

        self.assertEqual(biblioteca.livros, [{"id": 99}])


if __name__ == "__main__":
    unittest.main()
