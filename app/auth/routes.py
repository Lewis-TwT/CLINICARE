
from datetime import datetime, timezone

from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_user, logout_user, current_user, login_required

from app.extensions import db
from app.models.usuario import Usuario
from app.auth.forms import LoginForm


auth = Blueprint("auth", __name__)


@auth.route("/login", methods=["GET", "POST"])
def login():

    if current_user.is_authenticated:
        return redirect(url_for("dashboard.index"))

    form = LoginForm()

    if form.validate_on_submit():

        email = form.email.data.strip().lower()

        usuario = db.session.execute(
            db.select(Usuario).filter_by(email=email)
        ).scalar_one_or_none()

        if usuario and usuario.verificar_password(form.password.data):

            if not usuario.activo:
                flash("Tu cuenta está desactivada. Contacta al administrador.", "warning")
                return render_template("auth/login.html", form=form)

            login_user(usuario)

            usuario.ultimo_acceso = datetime.now(timezone.utc)
            db.session.commit()

            flash(
                f"Bienvenido, {usuario.nombres}.",
                "success"
            )

            return redirect(url_for("dashboard.index"))

        flash("Correo electrónico o contraseña incorrectos.", "danger")

    return render_template("auth/login.html", form=form)


@auth.route("/logout", methods=["POST"])
@login_required
def logout():

    logout_user()

    flash("Has cerrado sesión correctamente.", "success")

    return redirect(url_for("auth.login"))
