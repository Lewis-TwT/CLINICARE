
from datetime import date

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from flask_login import login_required
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.paciente import Paciente
from app.pacientes.forms import PacienteForm


pacientes = Blueprint("pacientes", __name__)



@pacientes.route("/")
@login_required
def index():

    busqueda = request.args.get("q", "").strip()
    estado = request.args.get("estado", "ACTIVO").upper()

    consulta = Paciente.query

    if estado == "ACTIVO":
        consulta = consulta.filter_by(activo=True)

    elif estado == "INACTIVO":
        consulta = consulta.filter_by(activo=False)

    elif estado != "TODOS":
        estado = "ACTIVO"
        consulta = consulta.filter_by(activo=True)

    if busqueda:
        consulta = consulta.filter(
            db.or_(
                Paciente.numero_documento.ilike(f"%{busqueda}%"),
                Paciente.nombres.ilike(f"%{busqueda}%"),
                Paciente.apellidos.ilike(f"%{busqueda}%")
            )
        )

    lista_pacientes = consulta.order_by(
        Paciente.id_paciente.desc()
    ).all()

    return render_template(
        "pacientes/index.html",
        pacientes=lista_pacientes,
        busqueda=busqueda,
        estado=estado
    )



@pacientes.route("/nuevo", methods=["GET", "POST"])
@login_required
def nuevo():

    form = PacienteForm()

    if form.validate_on_submit():

        documento = form.numero_documento.data.strip()

        existente = Paciente.query.filter_by(
            numero_documento=documento
        ).first()

        if existente:
            flash(
                "Ya existe un paciente con ese documento.",
                "danger"
            )
            return render_template("pacientes/nuevo.html", form=form)

        if form.fecha_nacimiento.data and form.fecha_nacimiento.data > date.today():
            flash(
                "La fecha de nacimiento no puede ser futura.",
                "danger"
            )
            return render_template("pacientes/nuevo.html", form=form)

        paciente = Paciente(
            numero_documento=documento,
            nombres=form.nombres.data.strip(),
            apellidos=form.apellidos.data.strip(),
            fecha_nacimiento=form.fecha_nacimiento.data,
            sexo=form.sexo.data or None,
            telefono=form.telefono.data.strip() or None,
            email=form.email.data.strip().lower() if form.email.data else None,
            direccion=form.direccion.data.strip() or None,
            contacto_emergencia=form.contacto_emergencia.data.strip() or None,
            telefono_emergencia=form.telefono_emergencia.data.strip() or None,
            activo=True
        )

        try:
            db.session.add(paciente)
            db.session.commit()

            flash("Paciente registrado correctamente.", "success")

            return redirect(url_for("pacientes.index"))

        except IntegrityError:
            db.session.rollback()
            flash("El documento ya está registrado.", "danger")

        except Exception:
            db.session.rollback()
            flash("Ocurrió un error al guardar el paciente.", "danger")

    return render_template(
        "pacientes/nuevo.html",
        form=form
    )


@pacientes.route("/<int:id_paciente>")
@login_required
def detalle(id_paciente):

    paciente = db.get_or_404(Paciente, id_paciente)

    return render_template(
        "pacientes/detalle.html",
        paciente=paciente
    )


@pacientes.route("/<int:id_paciente>/editar", methods=["GET", "POST"])
@login_required
def editar(id_paciente):

    paciente = db.get_or_404(Paciente, id_paciente)

    form = PacienteForm(obj=paciente)

    if form.validate_on_submit():

        documento = form.numero_documento.data.strip()

        existente = Paciente.query.filter(
            Paciente.numero_documento == documento,
            Paciente.id_paciente != id_paciente
        ).first()

        if existente:
            flash(
                "Otro paciente ya tiene ese número de documento.",
                "danger"
            )
            return render_template(
                "pacientes/editar.html",
                form=form,
                paciente=paciente
            )

        if form.fecha_nacimiento.data and form.fecha_nacimiento.data > date.today():
            flash(
                "La fecha de nacimiento no puede ser futura.",
                "danger"
            )
            return render_template(
                "pacientes/editar.html",
                form=form,
                paciente=paciente
            )

        paciente.numero_documento = documento
        paciente.nombres = form.nombres.data.strip()
        paciente.apellidos = form.apellidos.data.strip()
        paciente.fecha_nacimiento = form.fecha_nacimiento.data
        paciente.sexo = form.sexo.data or None
        paciente.telefono = form.telefono.data.strip() or None
        paciente.email = (
            form.email.data.strip().lower()
            if form.email.data else None
        )
        paciente.direccion = form.direccion.data.strip() or None
        paciente.contacto_emergencia = (
            form.contacto_emergencia.data.strip() or None
        )
        paciente.telefono_emergencia = (
            form.telefono_emergencia.data.strip() or None
        )

        try:
            db.session.commit()
            flash("Información del paciente actualizada correctamente.", "success")
            return redirect(
                url_for("pacientes.detalle", id_paciente=paciente.id_paciente)
            )

        except IntegrityError:
            db.session.rollback()
            flash("No se pudo actualizar: el documento ya está registrado.", "danger")

        except Exception:
            db.session.rollback()
            flash("Ocurrió un error al actualizar el paciente.", "danger")

    return render_template(
        "pacientes/editar.html",
        form=form,
        paciente=paciente
    )


@pacientes.route("/<int:id_paciente>/desactivar", methods=["POST"])
@login_required
def desactivar(id_paciente):

    paciente = db.get_or_404(Paciente, id_paciente)

    if not paciente.activo:
        flash("El paciente ya se encuentra inactivo.", "warning")
        return redirect(
            url_for("pacientes.detalle", id_paciente=id_paciente)
        )

    try:
        paciente.activo = False
        db.session.commit()

        flash("Paciente desactivado correctamente.", "success")

    except Exception:
        db.session.rollback()
        flash("No se pudo desactivar el paciente.", "danger")

    return redirect(
        url_for("pacientes.detalle", id_paciente=id_paciente)
    )


@pacientes.route("/<int:id_paciente>/reactivar", methods=["POST"])
@login_required
def reactivar(id_paciente):

    paciente = db.get_or_404(Paciente, id_paciente)

    if paciente.activo:
        flash("El paciente ya se encuentra activo.", "warning")
        return redirect(
            url_for("pacientes.detalle", id_paciente=id_paciente)
        )

    try:
        paciente.activo = True
        db.session.commit()

        flash("Paciente reactivado correctamente.", "success")

    except Exception:
        db.session.rollback()
        flash("No se pudo reactivar el paciente.", "danger")

    return redirect(
        url_for("pacientes.detalle", id_paciente=id_paciente)
    )
