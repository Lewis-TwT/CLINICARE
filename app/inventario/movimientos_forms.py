
from flask_wtf import FlaskForm
from wtforms import SelectField, IntegerField, StringField, SubmitField
from wtforms.validators import DataRequired, NumberRange, Length, Optional


class MovimientoInventarioForm(FlaskForm):

    tipo = SelectField(
        "Tipo de movimiento",
        choices=[
            ("ENTRADA", "Entrada"),
            ("SALIDA", "Salida")
        ],
        validators=[DataRequired()]
    )

    cantidad = IntegerField(
        "Cantidad",
        validators=[
            DataRequired(message="La cantidad es obligatoria."),
            NumberRange(
                min=1,
                message="La cantidad debe ser mayor que cero."
            )
        ]
    )

    motivo = StringField(
        "Motivo del movimiento",
        validators=[
            Optional(),
            Length(max=250)
        ]
    )

    submit = SubmitField("Registrar movimiento")
