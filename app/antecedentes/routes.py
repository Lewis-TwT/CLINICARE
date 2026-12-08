
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models.paciente import Paciente
from app.models.antecedente import AntecedenteMedico
from app.antecedentes.forms import AntecedenteForm


antecedentes = Blueprint("antecedentes", __name__)


def es_medico():
    return (
        current_user.is_authenticated
        and current_user.rol
        and current_user.rol.nombre == "MEDICO"
    )


def verificar_acceso():
    if not es_medico():
        flash(
            "Solo los médicos pueden acceder a los antecedentes clínicos.",
            "danger"
        )
        return False

    return True


@antecedentes.route("/")
@login_required
def index():

    if not verificar_acceso():
        return redirect(url_for("dashboard.index"))

    busqueda = request.args.get("busqueda", "").strip()

    consulta = Paciente.query.filter_by(activo=True)

    if busqueda:
        termino = f"%{busqueda}%"

        consulta = consulta.filter(
            db.or_(
                Paciente.numero_documento.ilike(termino),
                Paciente.nombres.ilike(termino),
                Paciente.apellidos.ilike(termino)
            )
        )

    pacientes = consulta.order_by(
        Paciente.apellidos.asc(),
        Paciente.nombres.asc()
    ).all()

    return render_template(
        "antecedentes/index.html",
        pacientes=pacientes,
        busqueda=busqueda
    )


@antecedentes.route("/paciente/<int:id_paciente>")
@login_required
def listar(id_paciente):

    if not verificar_acceso():
        return redirect(url_for("dashboard.index"))

    paciente = db.session.get(Paciente, id_paciente)

    if not paciente:
        flash("El paciente seleccionado no existe.", "danger")
        return redirect(url_for("antecedentes.index"))

    registros = (
        AntecedenteMedico.query
        .filter_by(id_paciente=id_paciente)
        .order_by(AntecedenteMedico.fecha_registro.desc())
        .all()
    )

    return render_template(
        "antecedentes/listar.html",
        paciente=paciente,
        antecedentes=registros
    )


@antecedentes.route("/nuevo/<int:id_paciente>", methods=["GET", "POST"])
@login_required
def nuevo(id_paciente):

    if not verificar_acceso():
        return redirect(url_for("dashboard.index"))

    paciente = db.session.get(Paciente, id_paciente)

    if not paciente:
        flash("El paciente seleccionado no existe.", "danger")
        return redirect(url_for("antecedentes.index"))

    form = AntecedenteForm()

    if form.validate_on_submit():

        antecedente = AntecedenteMedico(
            id_paciente=paciente.id_paciente,
            tipo=form.tipo.data,
            descripcion=form.descripcion.data.strip(),
            id_usuario_registro=current_user.id_usuario
        )

        try:
            db.session.add(antecedente)
            db.session.commit()

            flash(
                "Antecedente médico registrado correctamente.",
                "success"
            )

            return redirect(
                url_for(
                    "antecedentes.listar",
                    id_paciente=paciente.id_paciente
                )
            )

        except SQLAlchemyError:
            db.session.rollback()

            flash(
                "Ocurrió un error al registrar el antecedente.",
                "danger"
            )

    return render_template(
        "antecedentes/nuevo.html",
        form=form,
        paciente=paciente
    )


@antecedentes.route(
    "/editar/<int:id_antecedente>",
    methods=["GET", "POST"]
)
@login_required
def editar(id_antecedente):

    if not verificar_acceso():
        return redirect(url_for("dashboard.index"))

    antecedente = db.session.get(
        AntecedenteMedico,
        id_antecedente
    )

    if not antecedente:
        flash("El antecedente médico no existe.", "danger")
        return redirect(url_for("antecedentes.index"))

    form = AntecedenteForm()

    if form.validate_on_submit():

        antecedente.tipo = form.tipo.data
        antecedente.descripcion = form.descripcion.data.strip()

        try:
            db.session.commit()

            flash(
                "Antecedente médico actualizado correctamente.",
                "success"
            )

            return redirect(
                url_for(
                    "antecedentes.listar",
                    id_paciente=antecedente.id_paciente
                )
            )

        except SQLAlchemyError:
            db.session.rollback()

            flash(
                "Ocurrió un error al actualizar el antecedente.",
                "danger"
            )

    elif request.method == "GET":
        form.tipo.data = antecedente.tipo
        form.descripcion.data = antecedente.descripcion

    return render_template(
        "antecedentes/editar.html",
        form=form,
        antecedente=antecedente,
        paciente=antecedente.paciente
    )


@antecedentes.route(
    "/eliminar/<int:id_antecedente>",
    methods=["POST"]
)
@login_required
def eliminar(id_antecedente):

    if not verificar_acceso():
        return redirect(url_for("dashboard.index"))

    antecedente = db.session.get(
        AntecedenteMedico,
        id_antecedente
    )

    if not antecedente:
        flash("El antecedente médico no existe.", "danger")
        return redirect(url_for("antecedentes.index"))

    id_paciente = antecedente.id_paciente

    try:
        db.session.delete(antecedente)
        db.session.commit()

        flash(
            "Antecedente médico eliminado correctamente.",
            "success"
        )

    except SQLAlchemyError:
        db.session.rollback()

        flash(
            "No fue posible eliminar el antecedente médico.",
            "danger"
        )

    return redirect(
        url_for(
            "antecedentes.listar",
            id_paciente=id_paciente
        )
    )

