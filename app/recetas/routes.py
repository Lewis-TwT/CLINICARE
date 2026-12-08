
from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models.receta import Receta
from app.models.consulta import Consulta
from app.models.medico import Medico
from app.recetas.forms import RecetaForm


recetas = Blueprint("recetas", __name__)


def obtener_medico_actual():
    if not current_user.is_authenticated:
        return None

    if not current_user.rol or current_user.rol.nombre != "MEDICO":
        return None

    return Medico.query.filter_by(
        id_usuario=current_user.id_usuario
    ).first()


def verificar_acceso_consulta(consulta):
    medico = obtener_medico_actual()

    return (
        medico is not None
        and consulta.cita.id_medico == medico.id_medico
    )


@recetas.route("/nueva/<int:id_consulta>", methods=["GET", "POST"])
@login_required
def nueva(id_consulta):

    consulta = db.session.get(Consulta, id_consulta)

    if not consulta:
        flash("La consulta seleccionada no existe.", "danger")
        return redirect(url_for("consultas.index"))

    if not verificar_acceso_consulta(consulta):
        flash(
            "No tienes permiso para registrar recetas en esta consulta.",
            "danger"
        )
        return redirect(url_for("consultas.index"))

    form = RecetaForm()

    if form.validate_on_submit():

        receta = Receta(
            id_consulta=consulta.id_consulta,
            indicaciones_generales=form.indicaciones_generales.data.strip(),
            estado="ACTIVA"
        )

        try:
            db.session.add(receta)
            db.session.commit()

            flash("Receta registrada correctamente.", "success")

            return redirect(
                url_for("consultas.detalle", id_consulta=consulta.id_consulta)
            )

        except SQLAlchemyError:
            db.session.rollback()
            flash("Ocurrió un error al registrar la receta.", "danger")

    return render_template(
        "recetas/nueva.html",
        form=form,
        consulta=consulta
    )


@recetas.route("/editar/<int:id_receta>", methods=["GET", "POST"])
@login_required
def editar(id_receta):

    receta = db.session.get(Receta, id_receta)

    if not receta:
        flash("La receta no existe.", "danger")
        return redirect(url_for("consultas.index"))

    if not verificar_acceso_consulta(receta.consulta):
        flash("No tienes permiso para modificar esta receta.", "danger")
        return redirect(url_for("consultas.index"))

    if receta.estado != "ACTIVA":
        flash("Solo se pueden editar recetas activas.", "warning")
        return redirect(
            url_for(
                "consultas.detalle",
                id_consulta=receta.id_consulta
            )
        )

    form = RecetaForm()

    if form.validate_on_submit():

        receta.indicaciones_generales = (
            form.indicaciones_generales.data.strip()
        )

        try:
            db.session.commit()

            flash("Receta actualizada correctamente.", "success")

            return redirect(
                url_for(
                    "consultas.detalle",
                    id_consulta=receta.id_consulta
                )
            )

        except SQLAlchemyError:
            db.session.rollback()
            flash("Ocurrió un error al actualizar la receta.", "danger")

    elif not form.is_submitted():
        form.indicaciones_generales.data = receta.indicaciones_generales

    return render_template(
        "recetas/editar.html",
        form=form,
        receta=receta
    )


@recetas.route("/anular/<int:id_receta>", methods=["POST"])
@login_required
def anular(id_receta):

    receta = db.session.get(Receta, id_receta)

    if not receta:
        flash("La receta no existe.", "danger")
        return redirect(url_for("consultas.index"))

    if not verificar_acceso_consulta(receta.consulta):
        flash("No tienes permiso para anular esta receta.", "danger")
        return redirect(url_for("consultas.index"))

    if receta.estado != "ACTIVA":
        flash("Esta receta ya no está activa.", "warning")
        return redirect(
            url_for(
                "consultas.detalle",
                id_consulta=receta.id_consulta
            )
        )

    try:
        receta.estado = "ANULADA"
        db.session.commit()

        flash("La receta fue anulada correctamente.", "success")

    except SQLAlchemyError:
        db.session.rollback()
        flash("Ocurrió un error al anular la receta.", "danger")

    return redirect(
        url_for(
            "consultas.detalle",
            id_consulta=receta.id_consulta
        )
    )
