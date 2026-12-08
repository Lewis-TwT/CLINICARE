
from decimal import Decimal

from flask import (
    Blueprint, render_template, redirect,
    url_for, flash, request, abort
)
from flask_login import login_required, current_user
from sqlalchemy import or_
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models.medicamento import Medicamento
from app.inventario.forms import MedicamentoForm


inventario = Blueprint("inventario", __name__)


def requiere_inventario():
    if not current_user.is_authenticated:
        abort(401)

    if not current_user.rol or current_user.rol.nombre not in (
        "ADMINISTRADOR", "FARMACIA"
    ):
        abort(403)


@inventario.route("/")
@login_required
def index():
    requiere_inventario()

    busqueda = request.args.get("buscar", "").strip()
    estado = request.args.get("estado", "ACTIVOS")

    consulta = Medicamento.query

    if busqueda:
        consulta = consulta.filter(
            or_(
                Medicamento.nombre.ilike(f"%{busqueda}%"),
                Medicamento.concentracion.ilike(f"%{busqueda}%"),
                Medicamento.presentacion.ilike(f"%{busqueda}%")
            )
        )

    if estado == "ACTIVOS":
        consulta = consulta.filter_by(activo=True)
    elif estado == "INACTIVOS":
        consulta = consulta.filter_by(activo=False)

    medicamentos = consulta.order_by(Medicamento.nombre.asc()).all()

    return render_template(
        "inventario/index.html",
        medicamentos=medicamentos,
        buscar=busqueda,
        estado=estado
    )


@inventario.route("/nuevo", methods=["GET", "POST"])
@login_required
def nuevo():
    requiere_inventario()

    form = MedicamentoForm()

    if form.validate_on_submit():
        medicamento = Medicamento(
            nombre=form.nombre.data.strip(),
            descripcion=form.descripcion.data,
            concentracion=form.concentracion.data,
            presentacion=form.presentacion.data,
            precio_unitario=form.precio_unitario.data,
            stock_actual=form.stock_actual.data,
            stock_minimo=form.stock_minimo.data,
            activo=True
        )

        try:
            db.session.add(medicamento)
            db.session.commit()

            flash("Medicamento registrado correctamente.", "success")
            return redirect(url_for("inventario.index"))

        except SQLAlchemyError:
            db.session.rollback()
            flash("No se pudo registrar el medicamento.", "danger")

    return render_template(
        "inventario/nuevo.html",
        form=form
    )


@inventario.route("/<int:id_medicamento>")
@login_required
def detalle(id_medicamento):
    requiere_inventario()

    medicamento = db.session.get(Medicamento, id_medicamento)

    if not medicamento:
        flash("El medicamento no existe.", "danger")
        return redirect(url_for("inventario.index"))

    return render_template(
        "inventario/detalle.html",
        medicamento=medicamento
    )


@inventario.route("/editar/<int:id_medicamento>", methods=["GET", "POST"])
@login_required
def editar(id_medicamento):
    requiere_inventario()

    medicamento = db.session.get(Medicamento, id_medicamento)

    if not medicamento:
        flash("El medicamento no existe.", "danger")
        return redirect(url_for("inventario.index"))

    form = MedicamentoForm()

    if form.validate_on_submit():
        medicamento.nombre = form.nombre.data.strip()
        medicamento.descripcion = form.descripcion.data
        medicamento.concentracion = form.concentracion.data
        medicamento.presentacion = form.presentacion.data
        medicamento.precio_unitario = form.precio_unitario.data
        medicamento.stock_minimo = form.stock_minimo.data

        try:
            db.session.commit()
            flash("Medicamento actualizado correctamente.", "success")
            return redirect(
                url_for("inventario.detalle",
                        id_medicamento=medicamento.id_medicamento)
            )

        except SQLAlchemyError:
            db.session.rollback()
            flash("No se pudo actualizar el medicamento.", "danger")

    elif not form.is_submitted():
        form.nombre.data = medicamento.nombre
        form.descripcion.data = medicamento.descripcion
        form.concentracion.data = medicamento.concentracion
        form.presentacion.data = medicamento.presentacion
        form.precio_unitario.data = medicamento.precio_unitario
        form.stock_actual.data = medicamento.stock_actual
        form.stock_minimo.data = medicamento.stock_minimo

    return render_template(
        "inventario/editar.html",
        form=form,
        medicamento=medicamento
    )


@inventario.route("/desactivar/<int:id_medicamento>", methods=["POST"])
@login_required
def desactivar(id_medicamento):
    requiere_inventario()

    medicamento = db.session.get(Medicamento, id_medicamento)

    if not medicamento:
        flash("El medicamento no existe.", "danger")
        return redirect(url_for("inventario.index"))

    try:
        medicamento.activo = False
        db.session.commit()
        flash("Medicamento desactivado correctamente.", "success")

    except SQLAlchemyError:
        db.session.rollback()
        flash("No se pudo desactivar el medicamento.", "danger")

    return redirect(url_for("inventario.index"))


@inventario.route("/reactivar/<int:id_medicamento>", methods=["POST"])
@login_required
def reactivar(id_medicamento):
    requiere_inventario()

    medicamento = db.session.get(Medicamento, id_medicamento)

    if not medicamento:
        flash("El medicamento no existe.", "danger")
        return redirect(url_for("inventario.index"))

    try:
        medicamento.activo = True
        db.session.commit()
        flash("Medicamento reactivado correctamente.", "success")

    except SQLAlchemyError:
        db.session.rollback()
        flash("No se pudo reactivar el medicamento.", "danger")

    return redirect(url_for("inventario.index"))
