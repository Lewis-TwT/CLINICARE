
from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models.medicamento import Medicamento
from app.models.movimiento_inventario import MovimientoInventario
from app.inventario.movimientos_forms import MovimientoInventarioForm


movimientos = Blueprint("movimientos", __name__)


def requiere_farmacia():
    if not current_user.rol or current_user.rol.nombre not in (
        "ADMINISTRADOR", "FARMACIA"
    ):
        from flask import abort
        abort(403)


@movimientos.route("/<int:id_medicamento>")
@login_required
def historial(id_medicamento):
    requiere_farmacia()

    medicamento = db.session.get(Medicamento, id_medicamento)

    if not medicamento:
        flash("El medicamento no existe.", "danger")
        return redirect(url_for("inventario.index"))

    registros = (
        MovimientoInventario.query
        .filter_by(id_medicamento=id_medicamento)
        .order_by(MovimientoInventario.fecha_movimiento.desc())
        .all()
    )

    return render_template(
        "inventario/movimientos.html",
        medicamento=medicamento,
        movimientos=registros
    )


@movimientos.route("/nuevo/<int:id_medicamento>", methods=["GET", "POST"])
@login_required
def nuevo(id_medicamento):
    requiere_farmacia()

    medicamento = db.session.get(Medicamento, id_medicamento)

    if not medicamento:
        flash("El medicamento no existe.", "danger")
        return redirect(url_for("inventario.index"))

    if not medicamento.activo:
        flash("No se pueden registrar movimientos de un medicamento inactivo.", "warning")
        return redirect(
            url_for("inventario.detalle", id_medicamento=id_medicamento)
        )

    form = MovimientoInventarioForm()

    if form.validate_on_submit():
        tipo = form.tipo.data
        cantidad = form.cantidad.data

        if tipo == "SALIDA" and cantidad > medicamento.stock_actual:
            flash(
                "No hay existencias suficientes para registrar esta salida.",
                "danger"
            )
            return render_template(
                "inventario/nuevo_movimiento.html",
                form=form,
                medicamento=medicamento
            )

        try:
            if tipo == "ENTRADA":
                medicamento.stock_actual += cantidad

            elif tipo == "SALIDA":
                medicamento.stock_actual -= cantidad

            else:
                flash("Tipo de movimiento no permitido.", "danger")
                return render_template(
                    "inventario/nuevo_movimiento.html",
                    form=form,
                    medicamento=medicamento
                )

            registro = MovimientoInventario(
                id_medicamento=medicamento.id_medicamento,
                id_usuario=current_user.id_usuario,
                tipo=tipo,
                cantidad=cantidad,
                motivo=(form.motivo.data or "").strip() or None
            )

            db.session.add(registro)
            db.session.commit()

            flash("Movimiento registrado correctamente.", "success")

            return redirect(
                url_for(
                    "movimientos.historial",
                    id_medicamento=medicamento.id_medicamento
                )
            )

        except SQLAlchemyError:
            db.session.rollback()
            flash("No se pudo registrar el movimiento.", "danger")

    return render_template(
        "inventario/nuevo_movimiento.html",
        form=form,
        medicamento=medicamento
    )
