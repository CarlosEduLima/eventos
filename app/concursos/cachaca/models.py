from app.extensions import db
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid

class Inscricao(db.Model):
    __tablename__ = 'inscricao'
    __table_args__ = {'schema': 'pba-cachaca'}

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    nome = db.Column(db.String(120), nullable=False)
    telefone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    cpf_cnpj = db.Column(db.String(20), nullable=False)
    nir_cnpj_rural = db.Column(db.String(120), nullable=True)
    num_registro_mapa = db.Column(db.String(120), nullable=True)
    municipio = db.Column(db.String(50), nullable=True)
    estado = db.Column(db.String(50), nullable=True)
    cep = db.Column(db.String(10), nullable=True)
    nome_agroindustria = db.Column(db.String(120), nullable=True)
    endereco_agroindustria = db.Column(db.String(120), nullable=True)
    fonte_informacao = db.Column(db.String(120), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow())
    updated_at = db.Column(db.DateTime, default=datetime.utcnow())
    link_confirmacao = db.Column(db.String(150))
    confirmacao = db.Column(db.Boolean, default=False)

    categorias = db.relationship(
        "CategoriaInscricao",
        backref="inscricao",
        lazy=True
    )

    def to_dict(self):
        return {
            "id": str(self.id),
            "nome": self.nome,
            "telefone": self.telefone,
            "email": self.email,
            "cpf_cnpj": self.cpf_cnpj,
            "nir_cnpj_rural": self.nir_cnpj_rural,
            "municipio": self.municipio,
            "estado": self.estado,
            "cep": self.cep,
            "nome_agroindustria": self.nome_agroindustria,
            "endereco_agroindustria": self.endereco_agroindustria,
            "fonte_informacao": self.fonte_informacao,
            "link_confirmacao": self.link_confirmacao,
            "confirmacao": self.confirmacao
        }


class CategoriaInscricao(db.Model):
    __tablename__ = 'categoria_inscricao'
    __table_args__ = {'schema': 'pba-cachaca'}

    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    inscricao_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey('pba-cachaca.inscricao.id'),
        nullable=False
    )

    nome_produto = db.Column(db.String(120), nullable=True)
    lote = db.Column(db.String(120), nullable=True)
    compra_materia_prima = db.Column(db.Boolean, default=False)
    materias_primas_compradas = db.Column(db.String(255), nullable=True)
    capacidade_produtiva_anual = db.Column(db.String(120), nullable=True)
    quantidade_amostras = db.Column(db.String(120), nullable=True)
    quantidade_ml_embalagem = db.Column(db.String(120), nullable=True)
    data_fabricacao_amostra = db.Column(db.String(120), nullable=True)
    validade_amostra = db.Column(db.String(120), nullable=True)
    tipo_embalagem = db.Column(db.String(120), nullable=True)
    valor_comercializacao = db.Column(db.String(120), nullable=True)
    possui_selo_qualidade = db.Column(db.Boolean, default=False)
    produto_possui_ig = db.Column(db.Boolean, default=False)
    possui_premiacao = db.Column(db.Boolean, default=False)
    observacoes = db.Column(db.Text, nullable=True)
    codigo_unico = db.Column(db.String(10), nullable=True)
    categoria_inscricao = db.Column(db.String(120), nullable=True)
    anexo_documento = db.Column(db.String(255), nullable=True)
    madeiras_utizadas_cachaca_amarela = db.Column(db.String(255), nullable=True)

    def to_dict(self):
        return {
            "id": str(self.id),
            "inscricao_id": str(self.inscricao_id),
            "nome_produto": self.nome_produto,
            "lote": self.lote,
            "compra_materia_prima": self.compra_materia_prima,
            "materias_primas_compradas": self.materias_primas_compradas,
            "capacidade_produtiva_anual": self.capacidade_produtiva_anual,
            "quantidade_amostras": self.quantidade_amostras,
            "quantidade_ml_embalagem": self.quantidade_ml_embalagem,
            "data_fabricacao_amostra": self.data_fabricacao_amostra,
            "validade_amostra": self.validade_amostra,
            "tipo_embalagem": self.tipo_embalagem,
            "valor_comercializacao": self.valor_comercializacao,
            "possui_selo_qualidade": self.possui_selo_qualidade,
            "produto_possui_ig": self.produto_possui_ig,
            "possui_premiacao": self.possui_premiacao,
            "observacoes": self.observacoes,
            "codigo_unico": self.codigo_unico,
            "categoria_inscricao": self.categoria_inscricao,
            "anexo_documento": self.anexo_documento,
            "madeiras_utizadas_cachaca_amarela": self.madeiras_utizadas_cachaca_amarela
        }
