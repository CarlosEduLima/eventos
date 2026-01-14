import io, os
from flask import render_template, request, jsonify, redirect, url_for, send_file, current_app as app
from . import cachaca_bp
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
        if not CategoriaInscricao.query.filter_by(codigo_unico=code).first():
            return code
    return f"{prefix}-{secrets.token_hex(4)}"

@cachaca_bp.route("/")
def index():
    return render_template("formulario-cachaca.html")


# INSCRIÇÃO
@cachaca_bp.route("/inscricao", methods=["POST"])
def add_inscricao():
    try:
        cpf_cnpj = request.form["cpf_cnpj"]
        categoria_inscricao = request.form["categoria_inscricao"],
        
        if Inscricao.query.filter_by(cpf_cnpj=cpf_cnpj).first():
            return jsonify({"error": "CPF/CNPJ já inscrito"}), 400

        anexo_documento = request.files.get("laudo_fisico_quimico")
        anexo_filename = None
        if anexo_documento and anexo_documento.filename and allowed_file(anexo_documento.filename):
            filename = secure_filename(anexo_documento.filename)
            upload_dir = app.config.get("UPLOAD_FOLDER", "uploads")
            os.makedirs(upload_dir, exist_ok=True)
            laudo_path = os.path.join(upload_dir, filename)
            anexo_documento.save(laudo_path)
            anexo_filename = filename

        inscricao = Inscricao(
            nome=request.form["nome"],
            cpf_cnpj=cpf_cnpj,
            nir_cnpj_rural=request.form["nir_cnpj_rural"],
            num_registro_mapa=request.form["num_registro_mapa"],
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

        inscricao.link_confirmacao = url_for('cachaca.confirmacao', id_inscricao=str(inscricao.id), _external=True)
        db.session.commit()
        
        if categoria_inscricao:
            codigo_unico = generate_codigo_unico()
            incricao_categoria = CategoriaInscricao(
                inscricao_id=inscricao.id,
                nome_produto = request.form["nome_produto"],
                lote = request.form["lote"],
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
                compra_materia_prima = request.form.get["compra_materia_prima"],
                materias_primas_compradas = request.form["materias_primas_compradas"],
                tipo_embalagem = request.form["tipo_embalagem"],
                anexo_documento = anexo_filename,
                valor_comercializacao = request.form["valor_comercializacao"],
                observacoes = request.form["observacoes"],
                madeiras_utizadas_cachaca_amarela = request.form["madeiras_utizadas_cachaca_amarela"]
            )   

            db.session.add(incricao_categoria)
            db.session.commit()
        
        subject = "Confirmação de Inscrição"
        #send_email(inscricao.email, subject, 'email_template.html', nome=inscricao.nome, link_confirmacao=inscricao.link_confirmacao)

        return redirect(url_for("cachaca.index", success=True))

    except Exception as e:
        db.session.rollback()
        app.logger.exception(e)
        return jsonify({"error": str(e)}), 500
    
@cachaca_bp.route("/adicionar-categoria", methods=["POST"])
def add_categoria():
    try:
        anexo_documento = request.files.get("anexo_documento")
        anexo_filename = None
        if anexo_documento and anexo_documento.filename and allowed_file(anexo_documento.filename):
            filename = secure_filename(anexo_documento.filename)
            upload_dir = app.config.get("UPLOAD_FOLDER", "uploads")
            os.makedirs(upload_dir, exist_ok=True)
            laudo_path = os.path.join(upload_dir, filename)
            anexo_documento.save(laudo_path)
            anexo_filename = filename

        codigo_unico = generate_codigo_unico()
        inscricao_categoria = CategoriaInscricao(
            inscricao_id=request.form["inscricao_id"],
            nome_produto = request.form["nome_produto"],
            lote = request.form["lote"],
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
            produz_materia_prima = request.form.get("produz_materia_prima") == "on",
            compra_materia_prima = request.form.get("compra_materia_prima") == "on",
            materias_primas_compradas = request.form["materias_primas_compradas"],
            tipo_embalagem = request.form["tipo_embalagem"],
            anexo_documento = anexo_filename,
            valor_comercializacao = request.form["valor_comercializacao"],
            observacoes = request.form["observacoes"],
            madeiras_utizadas_cachaca_amarela = request.form["madeiras_utizadas_cachaca_amarela"]
        )   

        db.session.add(inscricao_categoria)
        db.session.commit()

        return redirect(url_for("index", success=True))
    except Exception as e:
        print(e)
        db.session.rollback()
        
        return jsonify({"error": str(e)}), 500
    
@cachaca_bp.route("/check-cpf-cnpj", methods=["GET"])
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
    
@cachaca_bp.route("/download_excel", methods=["GET"])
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

@cachaca_bp.route("/confirmacao/<id_inscricao>", methods=['GET'])
def confirmacao(id_inscricao):
    inscricao = Inscricao.query.filter_by(id=id_inscricao).first_or_404()
    if not inscricao.confirmacao:
        inscricao.confirmacao = True
        db.session.commit()
    return render_template('inscricao_confirmada.html')