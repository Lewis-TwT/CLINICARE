
from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_required
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.consultorio import Consultorio


consultorios = Blueprint("consultorios", __name__)


@consultorios.route("/")
@login_required
def index():
    busqueda = request.args.get("busqueda", "").strip()
    estado = request.args.get("estado", "ACTIVOS")

    consulta = db.select(Consultorio)

    if busqueda:
        consulta = consulta.where(
            db.or_(
                Consultorio.nombre.ilike(f"%{busqueda}%"),
                Consultorio.ubicacion.ilike(f"%{busqueda}%")
            )
        )

    if estado == "ACTIVOS":
        consulta = consulta.where(Consultorio.activo.is_(True))
    elif estado == "INACTIVOS":
        consulta = consulta.where(Consultorio.activo.is_(False))

    lista = db.session.execute(
        consulta.order_by(Consultorio.nombre)
    ).scalars().all()

    return render_template(
        "consultorios/index.html",
        consultorios=lista,
        busqueda=busqueda,
        estado=estado
    )


@consultorios.route("/nuevo", methods=["GET", "POST"])
@login_required
def nuevo():
    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        ubicacion = request.form.get("ubicacion", "").strip()
        descripcion = request.form.get("descripcion", "").strip()

        if not nombre:
            flash("El nombre del consultorio es obligatorio.", "warning")
            return render_template("consultorios/nuevo.html")

        if len(nombre) > 100 or len(ubicacion) > 150:
            flash("El nombre o la ubicación superan el límite permitido.", "warning")
            return render_template("consultorios/nuevo.html")

        existente = db.session.execute(
            db.select(Consultorio).where(
                func.lower(Consultorio.nombre) == nombre.lower()
            )
        ).scalar_one_or_none()

        if existente:
            flash("Ya existe un consultorio con ese nombre.", "warning")
            return render_template("consultorios/nuevo.html")

        consultorio = Consultorio(
            nombre=nombre,
            ubicacion=ubicacion or None,
            descripcion=descripcion or None,
            activo=True
        )

        try:
            db.session.add(consultorio)
            db.session.commit()
            flash("Consultorio registrado correctamente.", "success")
            return redirect(url_for("consultorios.index"))
        except IntegrityError:
            db.session.rollback()
            flash("No se pudo registrar. Comprueba que el nombre no esté repetido.", "danger")

    return render_template("consultorios/nuevo.html")


@consultorios.route("/<int:id_consultorio>/editar", methods=["GET", "POST"])
@login_required
def editar(id_consultorio):
    consultorio = db.get_or_404(Consultorio, id_consultorio)

    if not consultorio.activo:
        flash("No puedes editar un consultorio inactivo. Primero debes reactivarlo.", "warning")
        return redirect(url_for("consultorios.index"))

    if request.method == "POST":
        nombre = request.form.get("nombre", "").strip()
        ubicacion = request.form.get("ubicacion", "").strip()
        descripcion = request.form.get("descripcion", "").strip()

        if not nombre:
            flash("El nombre del consultorio es obligatorio.", "warning")
        elif len(nombre) > 100 or len(ubicacion) > 150:
            flash("El nombre o la ubicación superan el límite permitido.", "warning")
        else:
            existente = db.session.execute(
                db.select(Consultorio).where(
                    func.lower(Consultorio.nombre) == nombre.lower(),
                    Consultorio.id_consultorio != id_consultorio
                )
            ).scalar_one_or_none()

            if existente:
                flash("Ya existe otro consultorio con ese nombre.", "warning")
            else:
                consultorio.nombre = nombre
                consultorio.ubicacion = ubicacion or None
                consultorio.descripcion = descripcion or None

                try:
                    db.session.commit()
                    flash("Consultorio actualizado correctamente.", "success")
                    return redirect(url_for("consultorios.index"))
                except IntegrityError:
                    db.session.rollback()
                    flash("No se pudo actualizar el consultorio.", "danger")

    return render_template(
        "consultorios/editar.html",
        consultorio=consultorio
    )


@consultorios.route("/<int:id_consultorio>/desactivar", methods=["POST"])
@login_required
def desactivar(id_consultorio):
    consultorio = db.get_or_404(Consultorio, id_consultorio)

    consultorio.activo = False
    db.session.commit()

    flash("Consultorio desactivado correctamente.", "success")
    return redirect(url_for("consultorios.index"))


@consultorios.route("/<int:id_consultorio>/reactivar", methods=["POST"])
@login_required
def reactivar(id_consultorio):
    consultorio = db.get_or_404(Consultorio, id_consultorio)

    consultorio.activo = True
    db.session.commit()

    flash("Consultorio reactivado correctamente.", "success")
    return redirect(url_for("consultorios.index"))
