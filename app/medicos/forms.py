
from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    TextAreaField,
    PasswordField,
    SelectField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    Length,
    Optional,
    Email,
    EqualTo
)


class EspecialidadForm(FlaskForm):

    nombre = StringField(
        "Nombre de la especialidad",
        validators=[
            DataRequired(
                message="El nombre de la especialidad es obligatorio."
            ),
            Length(max=100)
        ]
    )

    descripcion = TextAreaField(
        "Descripción",
        validators=[
            Optional(),
            Length(max=1000)
        ]
    )

    submit = SubmitField("Guardar especialidad")


class MedicoForm(FlaskForm):

    nombres = StringField(
        "Nombres",
        validators=[
            DataRequired(message="Los nombres son obligatorios."),
            Length(max=100)
        ]
    )

    apellidos = StringField(
        "Apellidos",
        validators=[
            DataRequired(message="Los apellidos son obligatorios."),
            Length(max=100)
        ]
    )

    email = StringField(
        "Correo electrónico",
        validators=[
            DataRequired(message="El correo es obligatorio."),
            Email(message="Introduce un correo válido."),
            Length(max=150)
        ]
    )

    password = PasswordField(
        "Contraseña",
        validators=[
            DataRequired(message="La contraseña es obligatoria."),
            Length(min=8, max=128)
        ]
    )

    confirmar_password = PasswordField(
        "Confirmar contraseña",
        validators=[
            DataRequired(message="Confirma la contraseña."),
            EqualTo(
                "password",
                message="Las contraseñas no coinciden."
            )
        ]
    )

    id_especialidad = SelectField(
        "Especialidad",
        coerce=int,
        validators=[
            DataRequired(message="Selecciona una especialidad.")
        ]
    )

    numero_licencia = StringField(
        "Número de licencia profesional",
        validators=[
            DataRequired(message="El número de licencia es obligatorio."),
            Length(max=50)
        ]
    )

    telefono = StringField(
        "Teléfono",
        validators=[
            Optional(),
            Length(max=20)
        ]
    )

    submit = SubmitField("Registrar médico")


class EditarMedicoForm(FlaskForm):

    nombres = StringField("Nombres", validators=[
        DataRequired(message="Los nombres son obligatorios."),
        Length(max=100)
    ])

    apellidos = StringField("Apellidos", validators=[
        DataRequired(message="Los apellidos son obligatorios."),
        Length(max=100)
    ])

    email = StringField("Correo electrónico", validators=[
        DataRequired(message="El correo es obligatorio."),
        Email(message="Introduce un correo válido."),
        Length(max=150)
    ])

    id_especialidad = SelectField(
        "Especialidad",
        coerce=int,
        validators=[
            DataRequired(message="Selecciona una especialidad.")
        ]
    )

    numero_licencia = StringField(
        "Número de licencia profesional",
        validators=[
            DataRequired(message="El número de licencia es obligatorio."),
            Length(max=50)
        ]
    )

    telefono = StringField("Teléfono", validators=[
        Optional(),
        Length(max=20)
    ])

    submit = SubmitField("Guardar cambios")
