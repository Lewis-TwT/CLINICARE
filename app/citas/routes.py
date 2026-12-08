
from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo
from functools import wraps

from flask import (
    Blueprint,
    render_template,
    redirect,
    url_for,
    flash,
    request,
    abort
)
from flask_login import login_required, current_user

from app.extensions import db
from app.models.horario import HorarioMedico
from app.models.medico import Medico
from app.models.usuario import Usuario
from app.models.rol import Rol
from app.models.paciente import Paciente
from app.models.consultorio import Consultorio
from app.models.cita import Cita

from app.citas.forms import HorarioMedicoForm, CitaForm


citas = Blueprint("citas", __name__)

ZONA_LOCAL = ZoneInfo("America/La_Paz")
DURACION_CITA = timedelta(minutes=30)

DIAS_SEMANA = {
    0: "Lunes",
    1: "Martes",
    2: "Miércoles",
    3: "Jueves",
    4: "Viernes",
    5: "Sábado",
    6: "Domingo"
}

ESTADOS_ACTIVOS = ["PROGRAMADA", "CONFIRMADA"]


# =========================================================
# CONTROL DE PERMISOS
# =========================================================

def requiere_roles(*roles_permitidos):
    def decorador(funcion):
        @wraps(funcion)
        @login_required
        def funcion_protegida(*args, **kwargs):

            if current_user.rol.nombre not in roles_permitidos:
                abort(403)

            return funcion(*args, **kwargs)

        return funcion_protegida

    return decorador


def obtener_medico_usuario_actual():
    return Medico.query.filter_by(
        id_usuario=current_user.id_usuario
    ).first()


# =========================================================
# FUNCIONES AUXILIARES
# =========================================================

def cargar_medicos_activos():
    return (
        Medico.query
        .join(Usuario, Medico.id_usuario == Usuario.id_usuario)
        .join(Rol, Usuario.id_rol == Rol.id_rol)
        .filter(
            Usuario.activo.is_(True),
            Rol.nombre == "MEDICO"
        )
        .order_by(Usuario.apellidos.asc())
        .all()
    )


def existe_cruce_horario(
    id_medico,
    dia_semana,
    hora_inicio,
    hora_fin,
    id_excluir=None
):
    consulta = HorarioMedico.query.filter(
        HorarioMedico.id_medico == id_medico,
        HorarioMedico.dia_semana == dia_semana,
        HorarioMedico.activo.is_(True),
        HorarioMedico.hora_inicio < hora_fin,
        HorarioMedico.hora_fin > hora_inicio
    )

    if id_excluir is not None:
        consulta = consulta.filter(
            HorarioMedico.id_horario != id_excluir
        )

    return consulta.first() is not None


def cargar_formulario_cita(form):
    pacientes = (
        Paciente.query
        .filter_by(activo=True)
        .order_by(Paciente.apellidos, Paciente.nombres)
        .all()
    )

    medicos = cargar_medicos_activos()

    consultorios = (
        Consultorio.query
        .filter_by(activo=True)
        .order_by(Consultorio.nombre)
        .all()
    )

    form.id_paciente.choices = [
        (
            paciente.id_paciente,
            f"{paciente.apellidos}, {paciente.nombres} "
            f"({paciente.numero_documento})"
        )
        for paciente in pacientes
    ]

    form.id_medico.choices = [
        (
            medico.id_medico,
            f"Dr. {medico.usuario.nombres} {medico.usuario.apellidos} "
            f"- {medico.especialidad.nombre}"
        )
        for medico in medicos
    ]

    form.id_consultorio.choices = [
        (
            consultorio.id_consultorio,
            consultorio.nombre
        )
        for consultorio in consultorios
    ]

    return pacientes, medicos, consultorios


def validar_disponibilidad_cita(
    id_paciente,
    id_medico,
    id_consultorio,
    fecha_hora,
    id_excluir=None
):
    hora_fin = fecha_hora + DURACION_CITA

    if fecha_hora <= datetime.now(ZONA_LOCAL):
        return "No puedes registrar una cita en una fecha u hora pasada."

    medico = db.session.get(Medico, id_medico)
    paciente = db.session.get(Paciente, id_paciente)
    consultorio = db.session.get(Consultorio, id_consultorio)

    if not paciente or not paciente.activo:
        return "El paciente seleccionado no está activo."

    if (
        not medico
        or not medico.usuario.activo
        or medico.usuario.rol.nombre != "MEDICO"
    ):
        return "El médico seleccionado no está activo."

    if not consultorio or not consultorio.activo:
        return "El consultorio seleccionado no está activo."

    dia = fecha_hora.weekday()
    hora_inicio = fecha_hora.time()
    hora_final = hora_fin.time()

    horario_disponible = HorarioMedico.query.filter(
        HorarioMedico.id_medico == id_medico,
        HorarioMedico.dia_semana == dia,
        HorarioMedico.activo.is_(True),
        HorarioMedico.hora_inicio <= hora_inicio,
        HorarioMedico.hora_fin >= hora_final
    ).first()

    if not horario_disponible:
        return (
            "El médico no tiene un horario disponible que cubra "
            "los 30 minutos de esta cita."
        )

    consulta = Cita.query.filter(
        Cita.estado.in_(ESTADOS_ACTIVOS),
        Cita.fecha_hora < hora_fin,
        Cita.fecha_hora > fecha_hora - DURACION_CITA
    )

    if id_excluir is not None:
        consulta = consulta.filter(
            Cita.id_cita != id_excluir
        )

    citas_existentes = consulta.all()

    for existente in citas_existentes:
        fin_existente = existente.fecha_hora + DURACION_CITA

        se_cruza = (
            existente.fecha_hora < hora_fin
            and fin_existente > fecha_hora
        )

        if not se_cruza:
            continue

        if existente.id_medico == id_medico:
            return "El médico ya tiene otra cita en ese horario."

        if existente.id_consultorio == id_consultorio:
            return "El consultorio ya está ocupado en ese horario."

        if existente.id_paciente == id_paciente:
            return "El paciente ya tiene otra cita en ese horario."

    return None


def preparar_fecha_hora(form):
    return datetime.combine(
        form.fecha.data,
        form.hora.data,
        tzinfo=ZONA_LOCAL
    )


# =========================================================
# HORARIOS MÉDICOS: SOLO ADMINISTRADOR
# =========================================================

@citas.route("/horarios")
@requiere_roles("ADMINISTRADOR")
def horarios():

    horarios_medicos = (
        HorarioMedico.query
        .join(Medico)
        .join(Usuario, Medico.id_usuario == Usuario.id_usuario)
        .order_by(
            HorarioMedico.dia_semana,
            HorarioMedico.hora_inicio
        )
        .all()
    )

    return render_template(
        "citas/horarios.html",
        horarios=horarios_medicos,
        dias=DIAS_SEMANA
    )


@citas.route("/horarios/nuevo", methods=["GET", "POST"])
@requiere_roles("ADMINISTRADOR")
def nuevo_horario():

    form = HorarioMedicoForm()
    medicos_activos = cargar_medicos_activos()

    form.id_medico.choices = [
        (
            medico.id_medico,
            f"{medico.usuario.nombres} {medico.usuario.apellidos}"
        )
        for medico in medicos_activos
    ]

    if not medicos_activos:
        flash(
            "Primero debes registrar o reactivar un médico.",
            "warning"
        )
        return redirect(url_for("citas.horarios"))

    if form.validate_on_submit():

        medico = db.session.get(Medico, form.id_medico.data)

        if not medico or not medico.usuario.activo:
            flash("Selecciona un médico activo.", "warning")

        elif existe_cruce_horario(
            medico.id_medico,
            form.dia_semana.data,
            form.hora_inicio.data,
            form.hora_fin.data
        ):
            flash(
                "El médico ya tiene un horario que se cruza con ese intervalo.",
                "warning"
            )

        else:
            horario = HorarioMedico(
                id_medico=medico.id_medico,
                dia_semana=form.dia_semana.data,
                hora_inicio=form.hora_inicio.data,
                hora_fin=form.hora_fin.data
            )

            db.session.add(horario)
            db.session.commit()

            flash("Horario registrado correctamente.", "success")
            return redirect(url_for("citas.horarios"))

    return render_template(
        "citas/nuevo_horario.html",
        form=form
    )


@citas.route(
    "/horarios/<int:id_horario>/editar",
    methods=["GET", "POST"]
)
@requiere_roles("ADMINISTRADOR")
def editar_horario(id_horario):

    horario = db.session.get(HorarioMedico, id_horario)

    if not horario:
        flash("El horario no existe.", "danger")
        return redirect(url_for("citas.horarios"))

    if not horario.activo:
        flash(
            "No puedes editar un horario inactivo. "
            "Primero debes reactivarlo.",
            "warning"
        )
        return redirect(url_for("citas.horarios"))

    form = HorarioMedicoForm()
    medicos_activos = cargar_medicos_activos()

    form.id_medico.choices = [
        (
            medico.id_medico,
            f"{medico.usuario.nombres} {medico.usuario.apellidos}"
        )
        for medico in medicos_activos
    ]

    if horario.id_medico not in [
        medico.id_medico for medico in medicos_activos
    ]:
        form.id_medico.choices.append((
            horario.id_medico,
            f"{horario.medico.usuario.nombres} "
            f"{horario.medico.usuario.apellidos}"
        ))

    if form.validate_on_submit():

        medico = db.session.get(Medico, form.id_medico.data)

        if not medico or not medico.usuario.activo:
            flash("Selecciona un médico activo.", "warning")

        elif existe_cruce_horario(
            medico.id_medico,
            form.dia_semana.data,
            form.hora_inicio.data,
            form.hora_fin.data,
            horario.id_horario
        ):
            flash(
                "El médico ya tiene otro horario que se cruza con ese intervalo.",
                "warning"
            )

        else:
            horario.id_medico = medico.id_medico
            horario.dia_semana = form.dia_semana.data
            horario.hora_inicio = form.hora_inicio.data
            horario.hora_fin = form.hora_fin.data

            db.session.commit()

            flash("Horario actualizado correctamente.", "success")
            return redirect(url_for("citas.horarios"))

    elif not form.is_submitted():

        form.id_medico.data = horario.id_medico
        form.dia_semana.data = horario.dia_semana
        form.hora_inicio.data = horario.hora_inicio
        form.hora_fin.data = horario.hora_fin

    return render_template(
        "citas/editar_horario.html",
        form=form,
        horario=horario
    )


@citas.route(
    "/horarios/<int:id_horario>/desactivar",
    methods=["POST"]
)
@requiere_roles("ADMINISTRADOR")
def desactivar_horario(id_horario):

    horario = db.session.get(HorarioMedico, id_horario)

    if not horario:
        flash("El horario no existe.", "danger")

    elif not horario.activo:
        flash("El horario ya está desactivado.", "warning")

    else:
        horario.activo = False
        db.session.commit()
        flash("Horario desactivado correctamente.", "success")

    return redirect(url_for("citas.horarios"))


@citas.route(
    "/horarios/<int:id_horario>/reactivar",
    methods=["POST"]
)
@requiere_roles("ADMINISTRADOR")
def reactivar_horario(id_horario):

    horario = db.session.get(HorarioMedico, id_horario)

    if not horario:
        flash("El horario no existe.", "danger")

    elif horario.activo:
        flash("El horario ya está activo.", "warning")

    elif not horario.medico.usuario.activo:
        flash(
            "No puedes reactivar horarios de un médico inactivo.",
            "warning"
        )

    elif existe_cruce_horario(
        horario.id_medico,
        horario.dia_semana,
        horario.hora_inicio,
        horario.hora_fin
    ):
        flash(
            "No se puede reactivar: existe otro horario que se cruza.",
            "warning"
        )

    else:
        horario.activo = True
        db.session.commit()
        flash("Horario reactivado correctamente.", "success")

    return redirect(url_for("citas.horarios"))


# =========================================================
# GESTIÓN DE CITAS
# =========================================================

@citas.route("/")
@requiere_roles("ADMINISTRADOR", "RECEPCIONISTA", "MEDICO")
def listado_citas():

    estado = request.args.get("estado", "TODAS")

    consulta = (
        Cita.query
        .join(Paciente)
        .join(Medico)
        .order_by(Cita.fecha_hora.desc())
    )

    if estado in [
        "PROGRAMADA",
        "CONFIRMADA",
        "ATENDIDA",
        "CANCELADA",
        "AUSENTE"
    ]:
        consulta = consulta.filter(Cita.estado == estado)

    if current_user.rol.nombre == "MEDICO":
        medico = obtener_medico_usuario_actual()

        if not medico:
            abort(403)

        consulta = consulta.filter(
            Cita.id_medico == medico.id_medico
        )

    citas_registradas = consulta.all()

    return render_template(
        "citas/index.html",
        citas=citas_registradas,
        estado=estado,
        zona=ZONA_LOCAL
    )


@citas.route("/nueva", methods=["GET", "POST"])
@requiere_roles("ADMINISTRADOR", "RECEPCIONISTA")
def nueva_cita():

    form = CitaForm()
    pacientes, medicos, consultorios = cargar_formulario_cita(form)

    if not pacientes or not medicos or not consultorios:
        flash(
            "Para registrar una cita necesitas al menos un paciente, "
            "un médico y un consultorio activos.",
            "warning"
        )
        return redirect(url_for("citas.listado_citas"))

    if form.validate_on_submit():

        fecha_hora = preparar_fecha_hora(form)

        error = validar_disponibilidad_cita(
            form.id_paciente.data,
            form.id_medico.data,
            form.id_consultorio.data,
            fecha_hora
        )

        if error:
            flash(error, "warning")

        else:
            nueva = Cita(
                id_paciente=form.id_paciente.data,
                id_medico=form.id_medico.data,
                id_consultorio=form.id_consultorio.data,
                fecha_hora=fecha_hora,
                motivo=form.motivo.data.strip() if form.motivo.data else None,
                observaciones=(
                    form.observaciones.data.strip()
                    if form.observaciones.data else None
                ),
                estado="PROGRAMADA"
            )

            db.session.add(nueva)
            db.session.commit()

            flash("Cita registrada correctamente.", "success")
            return redirect(url_for("citas.listado_citas"))

    return render_template(
        "citas/nueva.html",
        form=form
    )


@citas.route(
    "/<int:id_cita>/editar",
    methods=["GET", "POST"]
)
@requiere_roles("ADMINISTRADOR", "RECEPCIONISTA")
def editar_cita(id_cita):

    cita = db.session.get(Cita, id_cita)

    if not cita:
        flash("La cita no existe.", "danger")
        return redirect(url_for("citas.listado_citas"))

    if cita.estado not in ESTADOS_ACTIVOS:
        flash(
            "Solo puedes editar citas programadas o confirmadas.",
            "warning"
        )
        return redirect(url_for("citas.listado_citas"))

    form = CitaForm()
    cargar_formulario_cita(form)

    if cita.id_paciente not in [
        int(valor) for valor, etiqueta in form.id_paciente.choices
    ]:
        form.id_paciente.choices.append((
            cita.id_paciente,
            f"{cita.paciente.apellidos}, {cita.paciente.nombres} "
            "(registro actual)"
        ))

    if cita.id_medico not in [
        int(valor) for valor, etiqueta in form.id_medico.choices
    ]:
        form.id_medico.choices.append((
            cita.id_medico,
            f"{cita.medico.usuario.nombres} "
            f"{cita.medico.usuario.apellidos} (registro actual)"
        ))

    if cita.id_consultorio not in [
        int(valor) for valor, etiqueta in form.id_consultorio.choices
    ]:
        form.id_consultorio.choices.append((
            cita.id_consultorio,
            f"{cita.consultorio.nombre} (registro actual)"
        ))

    if form.validate_on_submit():

        fecha_hora = preparar_fecha_hora(form)

        error = validar_disponibilidad_cita(
            form.id_paciente.data,
            form.id_medico.data,
            form.id_consultorio.data,
            fecha_hora,
            id_excluir=cita.id_cita
        )

        if error:
            flash(error, "warning")

        else:
            cita.id_paciente = form.id_paciente.data
            cita.id_medico = form.id_medico.data
            cita.id_consultorio = form.id_consultorio.data
            cita.fecha_hora = fecha_hora
            cita.motivo = (
                form.motivo.data.strip()
                if form.motivo.data else None
            )
            cita.observaciones = (
                form.observaciones.data.strip()
                if form.observaciones.data else None
            )

            db.session.commit()

            flash("Cita actualizada correctamente.", "success")
            return redirect(url_for("citas.listado_citas"))

    elif not form.is_submitted():

        fecha_local = cita.fecha_hora.astimezone(ZONA_LOCAL)

        form.id_paciente.data = cita.id_paciente
        form.id_medico.data = cita.id_medico
        form.id_consultorio.data = cita.id_consultorio
        form.fecha.data = fecha_local.date()
        form.hora.data = fecha_local.time().replace(tzinfo=None)
        form.motivo.data = cita.motivo
        form.observaciones.data = cita.observaciones

    return render_template(
        "citas/editar.html",
        form=form,
        cita=cita
    )


@citas.route(
    "/<int:id_cita>/estado/<string:nuevo_estado>",
    methods=["POST"]
)
@requiere_roles("ADMINISTRADOR", "RECEPCIONISTA", "MEDICO")
def cambiar_estado_cita(id_cita, nuevo_estado):

    cita = db.session.get(Cita, id_cita)

    if not cita:
        flash("La cita no existe.", "danger")
        return redirect(url_for("citas.listado_citas"))

    rol = current_user.rol.nombre

    if rol == "MEDICO":
        medico = obtener_medico_usuario_actual()

        if not medico or cita.id_medico != medico.id_medico:
            abort(403)

        if nuevo_estado not in ["ATENDIDA", "AUSENTE"]:
            abort(403)

    transiciones = {
        "CONFIRMADA": ["PROGRAMADA"],
        "ATENDIDA": ["CONFIRMADA"],
        "CANCELADA": ["PROGRAMADA", "CONFIRMADA"],
        "AUSENTE": ["CONFIRMADA"]
    }

    if nuevo_estado not in transiciones:
        flash("El estado solicitado no es válido.", "danger")

    elif cita.estado not in transiciones[nuevo_estado]:
        flash(
            "No se puede realizar ese cambio desde el estado actual.",
            "warning"
        )

    else:
        cita.estado = nuevo_estado
        db.session.commit()

        mensajes = {
            "CONFIRMADA": "Cita confirmada correctamente.",
            "ATENDIDA": "Cita marcada como atendida.",
            "CANCELADA": "Cita cancelada correctamente.",
            "AUSENTE": "Cita marcada como ausente."
        }

        flash(mensajes[nuevo_estado], "success")

    return redirect(url_for("citas.listado_citas"))
