from flask import Flask, render_template, request, redirect, url_for, flash, abort
from flask_wtf.csrf import CSRFProtect
from sqlalchemy import select, func
from config import Config
from models import db, Categoria, Chamado, STATUS, PRIORIDADES

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.from_object(Config)
    if test_config:
        app.config.update(test_config)
    if not app.config["SECRET_KEY"]:
        raise RuntimeError("Configure SECRET_KEY no arquivo .env")
    db.init_app(app)
    CSRFProtect(app)

    @app.cli.command("init-db")
    def init_db():
        db.create_all()
        for nome in ("Hardware", "Software", "Rede", "Outros"):
            if not db.session.scalar(select(Categoria).where(Categoria.nome == nome)):
                db.session.add(Categoria(nome=nome))
        db.session.commit()
        print("Banco inicializado.")

    @app.get("/")
    def dashboard():
        contagem = {s: db.session.scalar(select(func.count(Chamado.id)).where(Chamado.status == s)) for s in STATUS}
        recentes = db.session.scalars(select(Chamado).order_by(Chamado.id.desc()).limit(5)).all()
        return render_template("dashboard.html", contagem=contagem, chamados=recentes)

    @app.get("/chamados")
    def listar():
        status = request.args.get("status", "")
        consulta = select(Chamado).order_by(Chamado.id.desc())
        if status in STATUS:
            consulta = consulta.where(Chamado.status == status)
        return render_template("listar.html", chamados=db.session.scalars(consulta).all(), status=status, opcoes=STATUS)

    def formulario(chamado=None):
        categorias = db.session.scalars(select(Categoria).order_by(Categoria.nome)).all()
        dados = {}
        if chamado:
            dados = {k: getattr(chamado, k) for k in ("titulo", "descricao", "solicitante", "prioridade", "categoria_id")}
        if request.method == "POST":
            dados = {k: request.form.get(k, "").strip() for k in ("titulo", "descricao", "solicitante", "prioridade")}
            dados["categoria_id"] = request.form.get("categoria_id", type=int)
            valido = (0 < len(dados["titulo"]) <= 120 and 0 < len(dados["solicitante"]) <= 100
                      and 0 < len(dados["descricao"]) <= 5000 and dados["prioridade"] in PRIORIDADES
                      and dados["categoria_id"] in {c.id for c in categorias})
            if valido:
                registro = chamado or Chamado()
                for campo, valor in dados.items():
                    setattr(registro, campo, valor)
                db.session.add(registro)
                db.session.commit()
                flash("Chamado salvo com sucesso.")
                return redirect(url_for("detalhes", id=registro.id))
            flash("Confira os campos obrigatórios e seus limites.")
        return render_template("formulario.html", chamado=chamado, dados=dados, categorias=categorias, prioridades=PRIORIDADES)

    @app.route("/chamados/novo", methods=["GET", "POST"])
    def novo():
        return formulario()

    @app.get("/chamados/<int:id>")
    def detalhes(id):
        return render_template("detalhes.html", chamado=db.get_or_404(Chamado, id), opcoes=STATUS)

    @app.route("/chamados/<int:id>/editar", methods=["GET", "POST"])
    def editar(id):
        return formulario(db.get_or_404(Chamado, id))

    @app.post("/chamados/<int:id>/status")
    def alterar_status(id):
        chamado = db.get_or_404(Chamado, id)
        status = request.form.get("status")
        if status not in STATUS:
            abort(400)
        chamado.status = status
        db.session.commit()
        flash("Status atualizado.")
        return redirect(url_for("detalhes", id=id))

    @app.post("/chamados/<int:id>/excluir")
    def excluir(id):
        chamado = db.get_or_404(Chamado, id)
        db.session.delete(chamado)
        db.session.commit()
        flash("Chamado excluído.")
        return redirect(url_for("listar"))

    return app
