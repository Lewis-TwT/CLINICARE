
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
bcrypt = Bcrypt()
csrf = CSRFProtect()

login_manager.login_view = "auth.login"
login_manager.refresh_view = "auth.login"
login_manager.login_message = "Inicia sesión para acceder."
login_manager.login_message_category = "warning"


@login_manager.user_loader
def cargar_usuario(id_usuario):
    from app.models.usuario import Usuario

    try:
        return db.session.get(Usuario, int(id_usuario))
    except (ValueError, TypeError):
        return None

@login_manager.request_loader
def cargar_usuario_por_request(request):
    return None