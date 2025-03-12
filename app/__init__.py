from flask import Flask, jsonify, redirect, render_template, request, send_file, url_for, Response
from flask_sqlalchemy import SQLAlchemy
from flask_mail import Mail, Message
from flask_migrate import Migrate
from urllib.parse import unquote
from sqlalchemy.dialects.postgresql import UUID
from dotenv import load_dotenv
from datetime import datetime
import io
import pyexcel as p
import os
import uuid

load_dotenv()

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = os.getenv("DATABASE_URL")
db = SQLAlchemy(app)
migrate = Migrate(app, db)

USERNAME = os.getenv("ADMIN_USER_NAME")
PASSWORD = os.getenv("ADMIN_PASSWORD")

app.config["MAIL_SERVER"] = "smtp.cna.org.br"
app.config["MAIL_PORT"] = 587
app.config["MAIL_DEFAULT_SENDER"] = "premioartesalqueijo@cna.org.br"       
mail = Mail(app)

INSCRICAO_CONFIRMADA_TEMPLATE = 'inscricao_confirmada.html'
class Inscricao(db.Model):
    __tablename__ = 'inscricao'  
    __table_args__ = {'schema': 'premio-artesanal-queijo' }
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nome = db.Column(db.String(120), nullable=False)
    cpf_cnpj = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    telefone = db.Column(db.String(20), nullable=False)
    cep = db.Column(db.String(10), nullable=True)
    estado = db.Column(db.String(50), nullable=True)
    municipio = db.Column(db.String(50), nullable=True)
    nir_cnpj_rural = db.Column(db.String(120), nullable=True)
    nome_agroindustria = db.Column(db.String(120), nullable=True)
    endereco_agroindustria = db.Column(db.String(120), nullable=True)
    fonte_informacao = db.Column(db.String(120), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow())
    updated_at = db.Column(db.DateTime, default=datetime.utcnow())
    link_confirmacao = db.Column(db.String(150))
    confirmacao = db.Column(db.Boolean, default=False)
    
    def to_dict(self):
        return {
            "id": str(self.id),
            "nome": self.nome,
            "cpf_cnpj": self.cpf_cnpj,
            "email": self.email,
            "telefone": self.telefone,
            "cep": self.cep,
            "estado": self.estado,
            "municipio": self.municipio,
            "nir_cnpj_rural": self.nir_cnpj_rural,
            "nome_agroindustria": self.nome_agroindustria,
            "endereco_agroindustria": self.endereco_agroindustria,
            "fonte_informacao": self.fonte_informacao,
            "link_confirmacao": self.link_confirmacao,
            "confirmacao": self.confirmacao
        }

class CategoriaInscricao(db.Model):
    __tablename__ = 'categoria_inscricao'
    __table_args__ = {'schema': 'premio-artesanal-queijo' }
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    inscricao_id = db.Column(UUID(as_uuid=True), db.ForeignKey('premio-artesanal-queijo.inscricao.id'), nullable=False)
    nome_produto = db.Column(db.String(120), nullable=True)
    num_servico_inspecao = db.Column(db.String(120), nullable=True)
    lote = db.Column(db.String(120), nullable=True)
    capacidade_produtiva_anual = db.Column(db.String(120), nullable=True)
    quantidade_amostras = db.Column(db.String(120), nullable=True)
    quantidade_gramas_embalagem = db.Column(db.String(120), nullable=True)
    data_fabricacao_amostra = db.Column(db.String(120), nullable=True)
    validade_amostra = db.Column(db.String(120), nullable=True)
    producao_queijo_anual = db.Column(db.String(120), nullable=True)
    categoria_inscricao = db.Column(db.String(120), nullable=True) 
    inscricao = db.relationship('Inscricao', backref=db.backref('categorias', lazy=True))

    def to_dict(self):
        return {
            "id": str(self.id),
            "inscricao_id": str(self.inscricao_id),
            "nome_produto": self.nome_produto,
            "num_servico_inspecao" : self.nome_produto,
            "lote": self.lote,
            "capacidade_produtiva_anual": self.capacidade_produtiva_anual,
            "quantidade_amostras": self.quantidade_amostras,
            "quantidade_gramas_embalagem": self.quantidade_gramas_embalagem,
            "data_fabricacao_amostra": self.data_fabricacao_amostra,
            "validade_amostra": self.validade_amostra,
            "producao_queijo_anual": self.producao_queijo_anual,
            "categoria_inscricao": self.categoria_inscricao
        }

with app.app_context():
        db.create_all()

@app.route('/', methods=['GET'])
def index():
  
    return render_template('formulario.html')

def send_email(to_email, subject, template, **kwargs):
    with app.app_context():
        html_content = render_template(template, **kwargs)
        msg = Message(subject, recipients=[to_email], html=html_content)
        mail.send(msg)

@app.route("/inscricao", methods=["POST"])
def add_inscricao():
    try:
        nome = request.form["nome"]
        cpf_cnpj = request.form["cpf_cnpj"]
        nir_cnpj_rural = request.form["nir_cnpj_rural"]
        telefone = request.form["telefone"]
        email = request.form["email"]
        estado = request.form["estado"]
        municipio = request.form["municipio"]
        cep = request.form["cep"]
        nome_agroindustria = request.form["nome_agroindustria"]
        endereco_agroindustria = request.form["endereco_agroindustria"]
        nome_produto = request.form["nome_produto"]
        num_servico_inspecao = request.form["num_servico_inspecao"]
        lote = request.form["nome_produto"]
        capacidade_produtiva_anual = request.form["capacidade_produtiva_anual"]
        quantidade_amostras = request.form["quantidade_amostras"]
        quantidade_gramas_embalagem = request.form["quantidade_gramas_embalagem"]
        data_fabricacao_amostra = request.form["data_fabricacao_amostra"]
        validade_amostra = request.form["validade_amostra"]
        producao_queijo_anual = request.form["producao_queijo_anual"]
        categoria_inscricao = request.form["categoria_inscricao"]
        fonte_informacao = request.form["fonte_informacao"]

        new_inscription = Inscricao(
            nome=nome,
            cpf_cnpj=cpf_cnpj,
            email=email,
            telefone=telefone,
            cep=cep,
            estado=estado,
            municipio=municipio,
            nir_cnpj_rural=nir_cnpj_rural,
            nome_agroindustria=nome_agroindustria,
            endereco_agroindustria=endereco_agroindustria,
            fonte_informacao=fonte_informacao,
        )

        db.session.add(new_inscription)
        db.session.commit()

        new_inscription.link_confirmacao = url_for('confirmacao', id_inscricao=str(new_inscription.id), _external=True)
        db.session.commit()
        if categoria_inscricao:
            new_inscription_category = CategoriaInscricao(
                inscricao_id=new_inscription.id,
                nome_produto=nome_produto,
                num_servico_inspecao=num_servico_inspecao,
                lote=lote,
                capacidade_produtiva_anual=capacidade_produtiva_anual,
                quantidade_amostras=quantidade_amostras,
                quantidade_gramas_embalagem=quantidade_gramas_embalagem,
                data_fabricacao_amostra=data_fabricacao_amostra,
                validade_amostra=validade_amostra,
                producao_queijo_anual=producao_queijo_anual,
                categoria_inscricao=categoria_inscricao
            )

            db.session.add(new_inscription_category)
            db.session.commit()
        subject = "Confirmação de Inscrição"
        send_email(email, subject, 'email_template.html', nome=nome, link_confirmacao=new_inscription.link_confirmacao)

        return redirect(url_for("index", success=True))
    except Exception as e:
        print(e)
        db.session.rollback()
        return jsonify({"error": str(e)}), 500
    
@app.route("/adicionar-categoria", methods=["POST"])
def add_categoria():
    try:
        inscricao_id = request.form["inscricao_id"]
        nome_produto = request.form["nome_produto"]
        num_servico_inspecao = request.form["num_servico_inspecao"]
        lote = request.form["lote"]
        capacidade_produtiva_anual = request.form["capacidade_produtiva_anual"]
        quantidade_amostras = request.form["quantidade_amostras"]
        quantidade_gramas_embalagem = request.form["quantidade_gramas_embalagem"]
        data_fabricacao_amostra = request.form["data_fabricacao_amostra"]
        validade_amostra = request.form["validade_amostra"]
        producao_queijo_anual = request.form["producao_queijo_anual"]
        categoria_inscricao = request.form["categoria_inscricao"]

        new_inscription_category = CategoriaInscricao(
            inscricao_id=inscricao_id,
            nome_produto=nome_produto,
            num_servico_inspecao=num_servico_inspecao,
            lote=lote,
            capacidade_produtiva_anual=capacidade_produtiva_anual,
            quantidade_amostras=quantidade_amostras,
            quantidade_gramas_embalagem=quantidade_gramas_embalagem,
            data_fabricacao_amostra=data_fabricacao_amostra,
            validade_amostra=validade_amostra,
            producao_queijo_anual=producao_queijo_anual,
            categoria_inscricao=categoria_inscricao
        )

        db.session.add(new_inscription_category)
        db.session.commit()

        return redirect(url_for("index", success=True))
    except Exception as e:
        print(e)
        db.session.rollback()
        
        return jsonify({"error": str(e)}), 500
    
@app.route("/check-cpf-cnpj", methods=["GET"])
def check_cpf_cnpj():
    cpf_cnpj = request.args.get("cpf_cnpj")
    if not cpf_cnpj:
        return jsonify({"error": "CPF/CNPJ não fornecido"}), 400

    inscricao = Inscricao.query.filter_by(cpf_cnpj=cpf_cnpj).first()
    if inscricao:
        categorias = CategoriaInscricao.query.filter_by(inscricao_id=inscricao.id).all()
        inscricao_dict = inscricao.to_dict()
        inscricao_dict["categorias"] = [categoria.to_dict() for categoria in categorias]
        inscricao_dict["num_categorias"] = len(categorias)
        return jsonify({"data": inscricao_dict, "exist": True})
    else:
        return jsonify({"exist": False})
    
@app.route("/confirmacao/<id_inscricao>", methods=['GET'])
def confirmacao(id_inscricao):
    inscricao = Inscricao.query.filter_by(id=id_inscricao).first_or_404()
    first_name = inscricao.nome.split()[0]
    if not (inscricao.confirmacao):
        return  render_template('confirmacao_inscricao.html', id_inscricao=id_inscricao, nome=first_name)
    return  render_template(INSCRICAO_CONFIRMADA_TEMPLATE)

@app.route("/confirm/<id>", methods=['GET'])
def confirm(id):
    inscricao = Inscricao.query.filter_by(id=id).first_or_404()
    if not inscricao.confirmacao:
        inscricao.confirmacao = True
        db.session.commit()
        return  render_template('inscricao_confirmada.html'), 200
    return  render_template('inscricao_confirmada.html')

def check_auth(username, password):
    return username == USERNAME and password == PASSWORD

def authenticate():
    return Response(
        'Você precisa fazer login com credenciais válidas.', 401,
        {'WWW-Authenticate': 'Basic realm="Login Required"'}
    )

def requires_auth(f):
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not check_auth(auth.username, auth.password):
            return authenticate()
        return f(*args, **kwargs)
    return decorated

@app.route("/download_excel", methods=["GET"])
@requires_auth
def download_excel():
    query_sets = Inscricao.query.all()
    data = []

    for inscricao in query_sets:
        inscricao_dict = inscricao.to_dict()
        categorias = CategoriaInscricao.query.filter_by(inscricao_id=inscricao.id).all()
        
        if categorias:
            for categoria in categorias:
                categoria_dict = categoria.to_dict()
                combined_dict = {**inscricao_dict, **categoria_dict}
                data.append(combined_dict)
        else:
            data.append(inscricao_dict)

    output = io.BytesIO()
    sheet = p.get_sheet(records=data)
    sheet.save_to_memory("xlsx", output)
    output.seek(0)

    return send_file(
        output,
        as_attachment=True,
        download_name="Inscricoes.xlsx",
        mimetype="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
