# app/concursos/azeite/__init__.py
from flask import Blueprint

# Blueprint do módulo azeite
azeite_bp = Blueprint("azeite", __name__, template_folder="../../../templates")

# Importa models para manter compatibilidade
from .models import Inscricao, CategoriaInscricao

# Importa rotas (import tardio para evitar import circular)
from . import routes

__all__ = [
    "Inscricao",
    "CategoriaInscricao",
    "azeite_bp",
]
