import io, os
from flask import render_template, request, jsonify, redirect, url_for, send_file, current_app as app
from . import azeite_bp
from .models import Inscricao, CategoriaInscricao
from app.services import requires_auth, send_confirmation_email, send_email
from app.extensions import db
import pyexcel as p
from werkzeug.utils import secure_filename
import secrets

ALLOWED_EXT = {"pdf", "png", "jpg", "jpeg"}

def allowed_file(filename):
    return filename and "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXT

def generate_codigo_unico(prefix="CNA", digits=4, max_attempts=10):
    for _ in range(max_attempts):
        num = secrets.randbelow(9000) + 1000  # 1000-9999
        code = f"{prefix}-{num}"
        # verifica unicidade na tabela de categorias
        if not CategoriaInscricao.query.filter_by(codigo_unico=code).first():
            return code
    # fallback
    return f"{prefix}-{secrets.token_hex(4)}"

@azeite_bp.route("/")
def index():
    return render_template("formulario.html")


# INSCRIÇÃO
@azeite_bp.route("/inscricao", methods=["POST"])
def add_inscricao():
    try:
        cpf_cnpj = request.form["cpf_cnpj"]
        categoria_inscricao = request.form["categoria_inscricao"],
        
        if Inscricao.query.filter_by(cpf_cnpj=cpf_cnpj).first():
            return jsonify({"error": "CPF/CNPJ já inscrito"}), 400

        laudo_file = request.files.get("laudo_fisico_quimico")
        laudo_filename = None
        if laudo_file and laudo_file.filename and allowed_file(laudo_file.filename):
            filename = secure_filename(laudo_file.filename)
            upload_dir = app.config.get("UPLOAD_FOLDER", "uploads")
            os.makedirs(upload_dir, exist_ok=True)
            laudo_path = os.path.join(upload_dir, filename)
            laudo_file.save(laudo_path)
            laudo_filename = filename

        inscricao = Inscricao(
            nome=request.form["nome"],
            cpf_cnpj=cpf_cnpj,
            email=request.form["email"],
            telefone=request.form["telefone"],
            estado=request.form["estado"],
            municipio=request.form["municipio"],
            cep=request.form["cep"],
            nome_agroindustria = request.form["nome_agroindustria"],
            endereco_agroindustria = request.form["endereco_agroindustria"],
            fonte_informacao = request.form["fonte_informacao"],
            
        )
         
        db.session.add(inscricao)
        db.session.commit()

        inscricao.link_confirmacao = url_for('azeite.confirmacao', id_inscricao=str(inscricao.id), _external=True)
        db.session.commit()
        
        if categoria_inscricao:
            codigo_unico = generate_codigo_unico()
            incricao_categoria = CategoriaInscricao(
                inscricao_id=inscricao.id,
                nome_produto = request.form["nome_produto"],
                lote = request.form["nome_produto"],
                capacidade_produtiva_anual = request.form["capacidade_produtiva_anual"],
                quantidade_amostras = request.form["quantidade_amostras"],
                quantidade_ml_embalagem = request.form["quantidade_ml_embalagem"],
                data_fabricacao_amostra = request.form["data_fabricacao_amostra"],
                validade_amostra = request.form["validade_amostra"],
                categoria_inscricao = request.form["categoria_inscricao"],
                possui_premiacao = request.form.get("possui_premiacao") == "on",
                codigo_unico = codigo_unico,
                possui_selo_qualidade = request.form.get("possui_selo_qualidade") == "on",
                produto_possui_ig = request.form.get("produto_possui_ig") == "on",
                tipo_embalagem = request.form["tipo_embalagem"],
                valor_comercial = request.form["valor_comercial"],
                laudo_fisico_quimico = laudo_filename
            )

            db.session.add(incricao_categoria)
            db.session.commit()
        
        subject = "Confirmação de Inscrição"
        #send_email(inscricao.email, subject, 'email_template.html', nome=inscricao.nome, link_confirmacao=inscricao.link_confirmacao)

        return redirect(url_for("azeite.index", success=True))

    except Exception as e:
        db.session.rollback()
        app.logger.exception(e)
        return jsonify({"error": str(e)}), 500
    
@azeite_bp.route("/adicionar-categoria", methods=["POST"])
def add_categoria():
    try:
        inscricao_id = request.form["inscricao_id"]
        nome_produto = request.form["nome_produto"]
        lote = request.form["lote"]
        capacidade_produtiva_anual = request.form["capacidade_produtiva_anual"]
        quantidade_amostras = request.form["quantidade_amostras"]
        quantidade_ml_embalagem = request.form["quantidade_ml_embalagem"]
        data_fabricacao_amostra = request.form["data_fabricacao_amostra"]
        tipo_embalagem = request.form["tipo_embalagem"]
        valor_comercial = request.form["valor_comercial"]
        validade_amostra = request.form["validade_amostra"]
        possui_selo_qualidade = request.form.get("possui_selo_qualidade") == "on"
        produto_possui_ig = request.form.get("produto_possui_ig") == "on"
        producao_anual = request.form["producao_anual"]
        observacoes = request.form["observacoes"]
        codigo_unico = request.form["codigo_unico"]
        categoria_inscricao = request.form["categoria_inscricao"]

       
        new_inscription_category = CategoriaInscricao(
            inscricao_id=inscricao_id,
            nome_produto=nome_produto,
            lote=lote,
            capacidade_produtiva_anual=capacidade_produtiva_anual,
            quantidade_amostras=quantidade_amostras,
            quantidade_ml_embalagem=quantidade_ml_embalagem,
            data_fabricacao_amostra=data_fabricacao_amostra,
            tipo_embalagem=tipo_embalagem,
            valor_comercial=valor_comercial,
            possui_selo_qualidade=possui_selo_qualidade,
            produto_possui_ig = produto_possui_ig,
            codigo_unico=codigo_unico,
            validade_amostra=validade_amostra,
            producao_anual=producao_anual,
            observacoes=observacoes,
            categoria_inscricao=categoria_inscricao
        )

        db.session.add(new_inscription_category)
        db.session.commit()

        return redirect(url_for("index", success=True))
    except Exception as e:
        print(e)
        db.session.rollback()
        
        return jsonify({"error": str(e)}), 500
    
@azeite_bp.route("/check-cpf-cnpj", methods=["GET"])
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
    
@azeite_bp.route("/download_excel", methods=["GET"])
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

@azeite_bp.route("/confirmacao/<id_inscricao>", methods=['GET'])
def confirmacao(id_inscricao):
    inscricao = Inscricao.query.filter_by(id=id_inscricao).first_or_404()
    if not inscricao.confirmacao:
        inscricao.confirmacao = True
        db.session.commit()
    return render_template('inscricao_confirmada.html')