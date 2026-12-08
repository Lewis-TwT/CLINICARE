
from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    DateField,
    SelectField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    Optional,
    Length,
    Email
)


class PacienteForm(FlaskForm):

    numero_documento = StringField(
        "Número de documento",
        validators=[
            DataRequired(message="El número de documento es obligatorio."),
            Length(max=30, message="Máximo 30 caracteres.")
        ]
    )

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

    fecha_nacimiento = DateField(
        "Fecha de nacimiento",
        format="%Y-%m-%d",
        validators=[Optional()]
    )

    sexo = SelectField(
        "Sexo",
        choices=[
            ("", "Seleccionar"),
            ("MASCULINO", "Masculino"),
            ("FEMENINO", "Femenino"),
            ("OTRO", "Otro")
        ],
        validators=[Optional()]
    )

    telefono = StringField(
        "Teléfono",
        validators=[
            Optional(),
            Length(max=20)
        ]
    )

    email = StringField(
        "Correo electrónico",
        validators=[
            Optional(),
            Email(message="Ingresa un correo electrónico válido."),
            Length(max=150)
        ]
    )

    direccion = StringField(
        "Dirección",
        validators=[
            Optional(),
            Length(max=250)
        ]
    )

    contacto_emergencia = StringField(
        "Contacto de emergencia",
        validators=[
            Optional(),
            Length(max=150)
        ]
    )

    telefono_emergencia = StringField(
        "Teléfono de emergencia",
        validators=[
            Optional(),
            Length(max=20)
        ]
    )

    submit = SubmitField("Guardar paciente")
