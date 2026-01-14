from flask import Blueprint

cachaca_bp = Blueprint("cachaca", __name__, template_folder="/templates")

from .models import Inscricao, CategoriaInscricao

# Importa rotas (import tardio para evitar import circular)
from . import routes

__all__ = [
    "Inscricao",
    "CategoriaInscricao",
    "cachaca_bp",
]
