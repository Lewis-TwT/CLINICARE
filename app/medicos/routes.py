
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.especialidad import Especialidad
from app.models.medico import Medico
from app.models.usuario import Usuario
from app.models.rol import Rol

from app.medicos.forms import (
    EspecialidadForm,
    MedicoForm,
    EditarMedicoForm
)


medicos = Blueprint("medicos", __name__)


# ==========================================
# LISTAR Y BUSCAR ESPECIALIDADES
# ==========================================

@medicos.route("/especialidades")
@login_required
def especialidades():

    busqueda = request.args.get("q", "").strip()

    consulta = Especialidad.query

    if busqueda:
        consulta = consulta.filter(
            Especialidad.nombre.ilike(f"%{busqueda}%")
        )

    lista_especialidades = consulta.order_by(
        Especialidad.nombre.asc()
    ).all()

    return render_template(
        "medicos/especialidades.html",
        especialidades=lista_especialidades,
        busqueda=busqueda
    )


# ==========================================
# REGISTRAR NUEVA ESPECIALIDAD
# ==========================================

@medicos.route("/especialidades/nueva", methods=["GET", "POST"])
@login_required
def nueva_especialidad():

    form = EspecialidadForm()

    if form.validate_on_submit():

        nombre = form.nombre.data.strip()

        existente = Especialidad.query.filter(
            db.func.lower(Especialidad.nombre) == nombre.lower()
        ).first()

        if existente:
            flash("Ya existe una especialidad con ese nombre.", "warning")

            return render_template(
                "medicos/nueva_especialidad.html",
                form=form
            )

        especialidad = Especialidad(
            nombre=nombre,
            descripcion=form.descripcion.data.strip()
            if form.descripcion.data else None,
            activo=True
        )

        try:
            db.session.add(especialidad)
            db.session.commit()

            flash("Especialidad registrada correctamente.", "success")

            return redirect(url_for("medicos.especialidades"))

        except IntegrityError:
            db.session.rollback()
            flash(
                "No se pudo registrar la especialidad porque ya existe.",
                "danger"
            )

        except Exception:
            db.session.rollback()
            flash(
                "Ocurrió un error al registrar la especialidad.",
                "danger"
            )

    return render_template(
        "medicos/nueva_especialidad.html",
        form=form
    )


# ==========================================
# EDITAR ESPECIALIDAD
# ==========================================

@medicos.route(
    "/especialidades/<int:id_especialidad>/editar",
    methods=["GET", "POST"]
)
@login_required
def editar_especialidad(id_especialidad):

    especialidad = db.session.get(Especialidad, id_especialidad)

    if not especialidad:
        flash("La especialidad solicitada no existe.", "danger")
        return redirect(url_for("medicos.especialidades"))

    if not especialidad.activo:
        flash(
            "No puedes editar una especialidad inactiva. "
            "Primero debes reactivarla.",
            "warning"
        )
        return redirect(url_for("medicos.especialidades"))

    form = EspecialidadForm(obj=especialidad)

    if form.validate_on_submit():

        nombre = form.nombre.data.strip()

        existente = Especialidad.query.filter(
            db.func.lower(Especialidad.nombre) == nombre.lower(),
            Especialidad.id_especialidad != id_especialidad
        ).first()

        if existente:
            flash("Ya existe otra especialidad con ese nombre.", "warning")

        else:
            especialidad.nombre = nombre
            especialidad.descripcion = (
                form.descripcion.data.strip()
                if form.descripcion.data else None
            )

            try:
                db.session.commit()
                flash("Especialidad actualizada correctamente.", "success")
                return redirect(url_for("medicos.especialidades"))

            except Exception:
                db.session.rollback()
                flash("No se pudo actualizar la especialidad.", "danger")

    return render_template(
        "medicos/editar_especialidad.html",
        form=form,
        especialidad=especialidad
    )


# ==========================================
# DESACTIVAR ESPECIALIDAD
# ==========================================

@medicos.route(
    "/especialidades/<int:id_especialidad>/desactivar",
    methods=["POST"]
)
@login_required
def desactivar_especialidad(id_especialidad):

    especialidad = db.session.get(Especialidad, id_especialidad)

    if not especialidad:
        flash("La especialidad no existe.", "danger")
        return redirect(url_for("medicos.especialidades"))

    if not especialidad.activo:
        flash("La especialidad ya está desactivada.", "warning")
        return redirect(url_for("medicos.especialidades"))

    try:
        especialidad.activo = False
        db.session.commit()
        flash("Especialidad desactivada correctamente.", "success")

    except Exception:
        db.session.rollback()
        flash("No se pudo desactivar la especialidad.", "danger")

    return redirect(url_for("medicos.especialidades"))


# ==========================================
# REACTIVAR ESPECIALIDAD
# ==========================================

@medicos.route(
    "/especialidades/<int:id_especialidad>/reactivar",
    methods=["POST"]
)
@login_required
def reactivar_especialidad(id_especialidad):

    especialidad = db.session.get(Especialidad, id_especialidad)

    if not especialidad:
        flash("La especialidad no existe.", "danger")
        return redirect(url_for("medicos.especialidades"))

    if especialidad.activo:
        flash("La especialidad ya está activa.", "warning")
        return redirect(url_for("medicos.especialidades"))

    try:
        especialidad.activo = True
        db.session.commit()
        flash("Especialidad reactivada correctamente.", "success")

    except Exception:
        db.session.rollback()
        flash("No se pudo reactivar la especialidad.", "danger")

    return redirect(url_for("medicos.especialidades"))


# ==========================================
# REGISTRAR MÉDICO
# ==========================================

@medicos.route("/nuevo", methods=["GET", "POST"])
@login_required
def nuevo_medico():

    form = MedicoForm()

    especialidades_activas = Especialidad.query.filter_by(
        activo=True
    ).order_by(Especialidad.nombre.asc()).all()

    form.id_especialidad.choices = [
        (especialidad.id_especialidad, especialidad.nombre)
        for especialidad in especialidades_activas
    ]

    if form.validate_on_submit():

        email = form.email.data.strip().lower()
        licencia = form.numero_licencia.data.strip()

        if not especialidades_activas:
            flash(
                "No hay especialidades activas. Registra o reactiva "
                "una especialidad antes de continuar.",
                "warning"
            )

            return render_template("medicos/nuevo_medico.html", form=form)

        especialidad = Especialidad.query.filter_by(
            id_especialidad=form.id_especialidad.data,
            activo=True
        ).first()

        if not especialidad:
            flash("La especialidad seleccionada no está disponible.", "warning")
            return render_template("medicos/nuevo_medico.html", form=form)

        if Usuario.query.filter(
            db.func.lower(Usuario.email) == email
        ).first():
            flash("Ya existe un usuario con ese correo electrónico.", "warning")
            return render_template("medicos/nuevo_medico.html", form=form)

        if Medico.query.filter_by(numero_licencia=licencia).first():
            flash("Ya existe un médico con ese número de licencia.", "warning")
            return render_template("medicos/nuevo_medico.html", form=form)

        rol_medico = Rol.query.filter_by(
            nombre="MEDICO",
            activo=True
        ).first()

        if not rol_medico:
            flash("No se encontró el rol MEDICO activo.", "danger")
            return render_template("medicos/nuevo_medico.html", form=form)

        try:
            usuario = Usuario(
                nombres=form.nombres.data.strip(),
                apellidos=form.apellidos.data.strip(),
                email=email,
                id_rol=rol_medico.id_rol,
                activo=True
            )

            usuario.establecer_password(form.password.data)

            db.session.add(usuario)
            db.session.flush()

            medico = Medico(
                id_usuario=usuario.id_usuario,
                id_especialidad=especialidad.id_especialidad,
                numero_licencia=licencia,
                telefono=form.telefono.data.strip()
                if form.telefono.data else None
            )

            db.session.add(medico)
            db.session.commit()

            flash("Médico registrado correctamente.", "success")

            return redirect(url_for("medicos.nuevo_medico"))

        except IntegrityError:
            db.session.rollback()
            flash(
                "No se pudo registrar el médico. "
                "Verifica que el correo y la licencia no estén repetidos.",
                "danger"
            )

        except Exception:
            db.session.rollback()
            flash("Ocurrió un error al registrar el médico.", "danger")

    return render_template(
        "medicos/nuevo_medico.html",
        form=form
    )


# ==========================================
# LISTAR Y BUSCAR MÉDICOS
# ==========================================

@medicos.route("/")
@login_required
def listar_medicos():

    busqueda = request.args.get("q", "").strip()
    filtro_especialidad = request.args.get("especialidad", "").strip()
    estado = request.args.get("estado", "ACTIVOS").upper()

    consulta = db.session.query(Medico).join(
        Usuario,
        Medico.id_usuario == Usuario.id_usuario
    ).join(
        Especialidad,
        Medico.id_especialidad == Especialidad.id_especialidad
    )

    consulta = consulta.filter(
        Usuario.id_rol == Rol.id_rol,
        Rol.nombre == "MEDICO"
    )

    if busqueda:
        consulta = consulta.filter(
            db.or_(
                Usuario.nombres.ilike(f"%{busqueda}%"),
                Usuario.apellidos.ilike(f"%{busqueda}%"),
                Usuario.email.ilike(f"%{busqueda}%"),
                Medico.numero_licencia.ilike(f"%{busqueda}%")
            )
        )

    if filtro_especialidad:
        consulta = consulta.filter(
            Medico.id_especialidad == int(filtro_especialidad)
        )

    if estado == "ACTIVOS":
        consulta = consulta.filter(Usuario.activo.is_(True))
    elif estado == "INACTIVOS":
        consulta = consulta.filter(Usuario.activo.is_(False))

    lista_medicos = consulta.order_by(
        Usuario.apellidos.asc()
    ).all()

    especialidades = Especialidad.query.order_by(
        Especialidad.nombre.asc()
    ).all()

    return render_template(
        "medicos/medicos.html",
        medicos=lista_medicos,
        especialidades=especialidades,
        busqueda=busqueda,
        filtro_especialidad=filtro_especialidad,
        estado=estado
    )



@medicos.route("/<int:id_medico>/editar", methods=["GET", "POST"])
@login_required
def editar_medico(id_medico):

    medico = db.session.get(Medico, id_medico)

    if medico is None:
        flash("El médico no existe.", "danger")
        return redirect(url_for("medicos.listar_medicos"))

    if not medico.usuario.activo:
        flash("Primero debes reactivar al médico para editar sus datos.", "warning")
        return redirect(url_for("medicos.listar_medicos"))

    form = EditarMedicoForm(obj=medico)

    especialidades = Especialidad.query.filter_by(
        activo=True
    ).order_by(Especialidad.nombre).all()

    form.id_especialidad.choices = [
        (e.id_especialidad, e.nombre)
        for e in especialidades
    ]

    # Mantener visible la especialidad actual aunque esté inactiva.
    especialidad_actual = medico.especialidad

    if (
        especialidad_actual
        and not especialidad_actual.activo
        and not any(e.id_especialidad == especialidad_actual.id_especialidad
                    for e in especialidades)
    ):
        form.id_especialidad.choices.append((
            especialidad_actual.id_especialidad,
            especialidad_actual.nombre + " (Inactiva)"
        ))

    if request.method == "GET":
        form.nombres.data = medico.usuario.nombres
        form.apellidos.data = medico.usuario.apellidos
        form.email.data = medico.usuario.email
        form.id_especialidad.data = medico.id_especialidad
        form.numero_licencia.data = medico.numero_licencia
        form.telefono.data = medico.telefono

    if form.validate_on_submit():

        email = form.email.data.strip().lower()
        licencia = form.numero_licencia.data.strip()

        usuario_existente = Usuario.query.filter(
            db.func.lower(Usuario.email) == email,
            Usuario.id_usuario != medico.id_usuario
        ).first()

        licencia_existente = Medico.query.filter(
            Medico.numero_licencia == licencia,
            Medico.id_medico != medico.id_medico
        ).first()

        if usuario_existente:
            flash("Ese correo ya está registrado.", "danger")

        elif licencia_existente:
            flash("Ese número de licencia ya está registrado.", "danger")

        else:
            especialidad = db.session.get(
                Especialidad,
                form.id_especialidad.data
            )

            if not especialidad:
                flash("La especialidad seleccionada no existe.", "danger")

            elif (
                not especialidad.activo
                and especialidad.id_especialidad != medico.id_especialidad
            ):
                flash("No puedes asignar una especialidad inactiva.", "warning")

            else:
                medico.usuario.nombres = form.nombres.data.strip()
                medico.usuario.apellidos = form.apellidos.data.strip()
                medico.usuario.email = email
                medico.id_especialidad = especialidad.id_especialidad
                medico.numero_licencia = licencia
                medico.telefono = form.telefono.data.strip() if form.telefono.data else None

                db.session.commit()

                flash("Datos del médico actualizados correctamente.", "success")
                return redirect(url_for("medicos.listar_medicos"))

    return render_template(
        "medicos/editar_medico.html",
        form=form,
        medico=medico
    )


@medicos.route("/<int:id_medico>/desactivar", methods=["POST"])
@login_required
def desactivar_medico(id_medico):

    medico = db.session.get(Medico, id_medico)

    if medico is None:
        flash("El médico no existe.", "danger")
    elif not medico.usuario.activo:
        flash("El médico ya está desactivado.", "warning")
    else:
        medico.usuario.activo = False
        db.session.commit()
        flash("Médico desactivado correctamente.", "success")

    return redirect(url_for("medicos.listar_medicos"))


@medicos.route("/<int:id_medico>/reactivar", methods=["POST"])
@login_required
def reactivar_medico(id_medico):

    medico = db.session.get(Medico, id_medico)

    if medico is None:
        flash("El médico no existe.", "danger")
    elif medico.usuario.activo:
        flash("El médico ya está activo.", "warning")
    else:
        medico.usuario.activo = True
        db.session.commit()
        flash("Médico reactivado correctamente.", "success")

    return redirect(url_for("medicos.listar_medicos"))

