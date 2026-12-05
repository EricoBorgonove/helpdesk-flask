import unittest
from app import create_app
from models import db, Categoria, Chamado

class HelpDeskTest(unittest.TestCase):
    def setUp(self):
        self.app = create_app({"TESTING": True, "SECRET_KEY": "teste", "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:", "WTF_CSRF_ENABLED": False})
        self.client = self.app.test_client()
        self.app.test_cli_runner().invoke(args=["init-db"])
        with self.app.app_context():
            self.cat = db.session.execute(db.select(Categoria)).scalars().first().id

    def test_crud(self):
        dados = {"titulo":"Projetor", "descricao":"Sem imagem", "solicitante":"Ana", "prioridade":"Alta", "categoria_id":self.cat}
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.post("/chamados/novo", data=dados).status_code, 302)
        self.assertIn(b"Projetor", self.client.get("/chamados").data)
        dados["titulo"] = "Projetor da sala 2"
        self.assertEqual(self.client.post("/chamados/1/editar", data=dados).status_code, 302)
        self.assertEqual(self.client.post("/chamados/1/status", data={"status":"Resolvido"}).status_code, 302)
        self.assertIn(b"Projetor da sala 2", self.client.get("/chamados?status=Resolvido").data)
        self.assertNotIn(b"Projetor da sala 2", self.client.get("/chamados?status=Aberto").data)
        self.assertEqual(self.client.post("/chamados/1/excluir").status_code, 302)
        self.assertEqual(self.client.get("/chamados/1").status_code, 404)

    def test_validacao(self):
        self.client.post("/chamados/novo", data={"titulo":""})
        with self.app.app_context():
            self.assertEqual(db.session.query(Chamado).count(), 0)

if __name__ == "__main__":
    unittest.main()
