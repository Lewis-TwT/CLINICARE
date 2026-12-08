
import os

from flask import Flask, redirect, url_for
from flask_login import current_user

from config import Config

from app.extensions import (
    db,
    migrate,
    login_manager,
    bcrypt,
    csrf
)

import app.models


BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)


def create_app(config_class=Config):

    app = Flask(
        __name__,
        template_folder=os.path.join(BASE_DIR, "templates"),
        static_folder=os.path.join(BASE_DIR, "static")
    )

    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)

    from app.auth.routes import auth
    app.register_blueprint(auth, url_prefix="/auth")

    from app.dashboard.routes import dashboard
    app.register_blueprint(dashboard, url_prefix="/dashboard")

    from app.pacientes.routes import pacientes
    app.register_blueprint(pacientes, url_prefix="/pacientes")

    from app.medicos.routes import medicos
    app.register_blueprint(medicos, url_prefix="/medicos")

    from app.citas.routes import citas
    app.register_blueprint(citas, url_prefix="/citas")

    from app.consultorios.routes import consultorios
    app.register_blueprint(consultorios, url_prefix="/consultorios")

    from app.consultas.routes import consultas
    app.register_blueprint(consultas, url_prefix="/consultas")

    from app.antecedentes.routes import antecedentes
    app.register_blueprint(antecedentes, url_prefix="/antecedentes")

    from app.recetas.routes import recetas
    app.register_blueprint(recetas, url_prefix="/recetas")

    from app.inventario.routes import inventario
    app.register_blueprint(inventario, url_prefix="/inventario")

    from app.inventario.movimientos_routes import movimientos
    app.register_blueprint(
        movimientos,
        url_prefix="/inventario/movimientos"
    )

    from app.pagos.routes import pagos
    app.register_blueprint(pagos, url_prefix="/pagos")

    @app.route("/")
    def inicio():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard.index"))

        return redirect(url_for("auth.login"))

    return app
