from flask import render_template, request, Response, current_app as app
from flask_mail import Message
from functools import wraps
from app.config import Config
from app.extensions import mail

def send_confirmation_email(to_email):
    msg = Message("Confirmação de Inscrição", recipients=[to_email])
    msg.html = render_template("email_template.html")
    mail.send(msg)

def send_email(to_email, subject, template, **kwargs):
    with app.app_context():
        html_content = render_template(template, **kwargs)
        msg = Message(subject, recipients=[to_email], html=html_content)
        mail.send(msg)


def check_auth(username, password):
    return username == Config.ADMIN_USER_NAME and password == Config.ADMIN_PASSWORD

def authenticate():
    return Response(
        'Você precisa fazer login com credenciais válidas.', 401,
        {'WWW-Authenticate': 'Basic realm="Login Required"'}
    )

def requires_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not check_auth(auth.username, auth.password):
            return authenticate()
        return f(*args, **kwargs)
    return decorated