
from flask_wtf import FlaskForm

from wtforms import (
    TextAreaField,
    DecimalField,
    StringField,
    SubmitField
)

from wtforms.validators import (
    DataRequired,
    Optional,
    Length,
    NumberRange
)


class ConsultaForm(FlaskForm):

    motivo_consulta = TextAreaField(
        "Motivo de consulta",
        validators=[
            DataRequired(
                message="El motivo de consulta es obligatorio."
            )
        ]
    )

    sintomas = TextAreaField(
        "Síntomas",
        validators=[
            Optional()
        ]
    )

    observaciones = TextAreaField(
        "Observaciones",
        validators=[
            Optional()
        ]
    )

    diagnostico_registrado = TextAreaField(
        "Diagnóstico registrado por el médico",
        validators=[
            Optional()
        ]
    )

    tratamiento = TextAreaField(
        "Tratamiento indicado",
        validators=[
            Optional()
        ]
    )

    peso = DecimalField(
        "Peso (kg)",
        places=2,
        validators=[
            Optional(),
            NumberRange(
                min=0,
                max=999,
                message="Introduce un peso válido."
            )
        ]
    )

    altura = DecimalField(
        "Altura (cm)",
        places=2,
        validators=[
            Optional(),
            NumberRange(
                min=0,
                max=999,
                message="Introduce una altura válida."
            )
        ]
    )

    presion_arterial = StringField(
        "Presión arterial",
        validators=[
            Optional(),
            Length(max=20)
        ]
    )

    temperatura = DecimalField(
        "Temperatura (°C)",
        places=1,
        validators=[
            Optional(),
            NumberRange(
                min=0,
                max=99,
                message="Introduce una temperatura válida."
            )
        ]
    )

    submit = SubmitField("Guardar consulta")
