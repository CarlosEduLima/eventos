import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    MAIL_SERVER = "smtp.cna.org.br"
    MAIL_PORT = 587
    MAIL_DEFAULT_SENDER = "premioartesalpimenta@cna.org.br"

    ADMIN_USER_NAME = os.getenv("ADMIN_USER_NAME")
    ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD")
    INSCRICAO_CONFIRMADA_TEMPLATE = 'inscricao_confirmada.html'
    UPLOAD_FOLDER =  os.path.join(BASE_DIR, "..", "uploads")
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024