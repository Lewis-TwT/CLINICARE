
from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.cita import Cita
from app.models.consulta import Consulta
from app.models.medico import Medico
from app.consultas.forms import ConsultaForm


consultas = Blueprint("consultas", __name__)


def es_medico():
    return (
        current_user.is_authenticated
        and current_user.rol
        and current_user.rol.nombre == "MEDICO"
    )


@consultas.route("/")
@login_required
def index():

    consulta = (
        Cita.query
        .filter(Cita.estado == "CONFIRMADA")
        .order_by(Cita.fecha_hora.asc())
    )

    # Cada médico solamente visualiza sus propias citas.
    if es_medico():
        consulta = consulta.filter(
            Cita.id_medico.in_(
                db.session.query(Medico.id_medico).filter_by(
                    id_usuario=current_user.id_usuario
                )
            )
        )

    citas = consulta.all()

    return render_template(
        "consultas/index.html",
        citas=citas
    )


@consultas.route("/historial")
@login_required
def historial():

    consulta = (
        Consulta.query
        .join(Cita, Consulta.id_cita == Cita.id_cita)
        .order_by(Consulta.fecha_consulta.desc())
    )

    # Cada médico solamente puede consultar
    # el historial de sus propios pacientes atendidos.
    if es_medico():
        medico = Medico.query.filter_by(
            id_usuario=current_user.id_usuario
        ).first()

        if not medico:
            flash(
                "No existe un perfil médico asociado a tu usuario.",
                "danger"
            )
            return redirect(url_for("consultas.index"))

        consulta = consulta.filter(
            Cita.id_medico == medico.id_medico
        )

    consultas_registradas = consulta.all()

    return render_template(
        "consultas/historial.html",
        consultas=consultas_registradas
    )


@consultas.route("/nueva/<int:id_cita>", methods=["GET", "POST"])
@login_required
def nueva(id_cita):

    # Solo los médicos pueden registrar consultas.
    if not es_medico():
        flash(
            "Solo los médicos pueden registrar consultas clínicas.",
            "danger"
        )
        return redirect(url_for("consultas.index"))

    # Buscar al médico asociado al usuario autenticado.
    medico = Medico.query.filter_by(
        id_usuario=current_user.id_usuario
    ).first()

    if not medico:
        flash(
            "No existe un perfil médico asociado a tu usuario.",
            "danger"
        )
        return redirect(url_for("consultas.index"))

    cita = db.session.get(Cita, id_cita)

    if not cita:
        flash("La cita seleccionada no existe.", "danger")
        return redirect(url_for("consultas.index"))

    # Verificar que la cita pertenezca al médico.
    if cita.id_medico != medico.id_medico:
        flash(
            "No tienes permiso para atender esta cita.",
            "danger"
        )
        return redirect(url_for("consultas.index"))

    if cita.estado != "CONFIRMADA":
        flash(
            "Solo puedes registrar consultas de citas confirmadas.",
            "warning"
        )
        return redirect(url_for("consultas.index"))

    # Evitar registrar dos consultas para una misma cita.
    consulta_existente = Consulta.query.filter_by(
        id_cita=id_cita
    ).first()

    if consulta_existente:
        flash(
            "Esta cita ya tiene una consulta registrada.",
            "warning"
        )
        return redirect(url_for("consultas.index"))

    form = ConsultaForm()

    if form.validate_on_submit():

        nueva_consulta = Consulta(
            id_cita=cita.id_cita,
            motivo_consulta=form.motivo_consulta.data.strip(),
            sintomas=form.sintomas.data,
            observaciones=form.observaciones.data,
            diagnostico_registrado=form.diagnostico_registrado.data,
            tratamiento=form.tratamiento.data,
            peso=form.peso.data,
            altura=form.altura.data,
            presion_arterial=form.presion_arterial.data,
            temperatura=form.temperatura.data
        )

        try:
            db.session.add(nueva_consulta)

            # La cita pasa a estado atendida.
            cita.estado = "ATENDIDA"

            db.session.commit()

            flash(
                "Consulta médica registrada correctamente.",
                "success"
            )

            return redirect(url_for("consultas.index"))

        except IntegrityError:
            db.session.rollback()

            flash(
                "Esta cita ya tiene una consulta registrada.",
                "warning"
            )

        except Exception:
            db.session.rollback()

            flash(
                "Ocurrió un error al registrar la consulta.",
                "danger"
            )

    return render_template(
        "consultas/nueva.html",
        form=form,
        cita=cita
    )


@consultas.route("/<int:id_consulta>")
@login_required
def detalle(id_consulta):

    consulta = db.session.get(
        Consulta,
        id_consulta
    )

    if not consulta:
        flash("La consulta no existe.", "danger")
        return redirect(url_for("consultas.index"))

    if es_medico():
        medico = Medico.query.filter_by(
            id_usuario=current_user.id_usuario
        ).first()

        if not medico or consulta.cita.id_medico != medico.id_medico:
            flash(
                "No tienes permiso para consultar este registro.",
                "danger"
            )
            return redirect(url_for("consultas.index"))

    return render_template(
        "consultas/detalle.html",
        consulta=consulta
    )
