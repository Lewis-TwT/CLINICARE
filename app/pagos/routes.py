
from flask import Blueprint, render_template, redirect, url_for, flash, abort
from flask_login import login_required, current_user
from sqlalchemy.exc import SQLAlchemyError

from app.extensions import db
from app.models.pago import Pago
from app.models.paciente import Paciente
from app.models.consulta import Consulta
from app.models.cita import Cita
from app.pagos.forms import PagoForm


pagos = Blueprint("pagos", __name__)


def requiere_pagos():
    if not current_user.rol or current_user.rol.nombre not in (
        "ADMINISTRADOR",
        "CAJERO"
    ):
        abort(403)


@pagos.route("/")
@login_required
def index():
    requiere_pagos()

    registros = (
        Pago.query
        .order_by(Pago.fecha_pago.desc())
        .all()
    )

    total_pagado = sum(
        (p.monto for p in registros if p.estado == "PAGADO"),
        start=0
    )

    return render_template(
        "pagos/index.html",
        pagos=registros,
        total_pagado=total_pagado
    )


@pagos.route("/nuevo", methods=["GET", "POST"])
@login_required
def nuevo():
    requiere_pagos()

    form = PagoForm()

    pacientes = (
        Paciente.query
        .filter_by(activo=True)
        .order_by(Paciente.apellidos, Paciente.nombres)
        .all()
    )

    consultas = (
        Consulta.query
        .join(Consulta.cita)
        .filter(Cita.estado == "ATENDIDA")
        .order_by(Consulta.fecha_consulta.desc())
        .all()
    )

    form.id_paciente.choices = [
        (
            p.id_paciente,
            f"{p.apellidos}, {p.nombres} - CI: {p.numero_documento}"
        )
        for p in pacientes
    ]

    form.id_consulta.choices = [
        ("", "Sin consulta asociada")
    ] + [
        (
            str(c.id_consulta),
            (
                f"Consulta #{c.id_consulta} - "
                f"{c.cita.paciente.apellidos}, "
                f"{c.cita.paciente.nombres}"
            )
        )
        for c in consultas
    ]

    if form.validate_on_submit():

        paciente = db.session.get(
            Paciente,
            form.id_paciente.data
        )

        if not paciente or not paciente.activo:
            flash(
                "El paciente seleccionado no está disponible.",
                "danger"
            )
            return render_template(
                "pagos/nuevo.html",
                form=form
            )

        consulta = None

        if form.id_consulta.data:
            consulta = db.session.get(
                Consulta,
                form.id_consulta.data
            )

            if (
                not consulta
                or not consulta.cita
                or consulta.cita.id_paciente != paciente.id_paciente
                or consulta.cita.estado != "ATENDIDA"
            ):
                flash(
                    "La consulta seleccionada no corresponde al paciente.",
                    "danger"
                )
                return render_template(
                    "pagos/nuevo.html",
                    form=form
                )

        try:
            pago = Pago(
                id_paciente=paciente.id_paciente,
                id_consulta=consulta.id_consulta if consulta else None,
                id_usuario=current_user.id_usuario,
                monto=form.monto.data,
                metodo_pago=form.metodo_pago.data,
                estado="PAGADO",
                referencia=form.referencia.data or None
            )

            db.session.add(pago)
            db.session.commit()

            flash(
                "El pago se registró correctamente.",
                "success"
            )

            return redirect(
                url_for("pagos.detalle", id_pago=pago.id_pago)
            )

        except SQLAlchemyError:
            db.session.rollback()
            flash(
                "No se pudo registrar el pago. Inténtalo nuevamente.",
                "danger"
            )

    return render_template(
        "pagos/nuevo.html",
        form=form
    )


@pagos.route("/<int:id_pago>")
@login_required
def detalle(id_pago):
    requiere_pagos()

    pago = db.session.get(Pago, id_pago)

    if not pago:
        abort(404)

    return render_template(
        "pagos/detalle.html",
        pago=pago
    )


@pagos.route("/<int:id_pago>/anular", methods=["POST"])
@login_required
def anular(id_pago):
    requiere_pagos()

    if current_user.rol.nombre != "ADMINISTRADOR":
        abort(403)

    pago = db.session.get(Pago, id_pago)

    if not pago:
        abort(404)

    if pago.estado == "ANULADO":
        flash(
            "Este pago ya se encuentra anulado.",
            "warning"
        )
        return redirect(
            url_for("pagos.detalle", id_pago=id_pago)
        )

    try:
        pago.estado = "ANULADO"
        db.session.commit()

        flash(
            "El pago fue anulado correctamente.",
            "success"
        )

    except SQLAlchemyError:
        db.session.rollback()
        flash(
            "No se pudo anular el pago.",
            "danger"
        )

    return redirect(
        url_for("pagos.detalle", id_pago=id_pago)
    )
