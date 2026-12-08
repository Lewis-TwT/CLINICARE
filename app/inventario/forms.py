
from flask_wtf import FlaskForm
from wtforms import (
    StringField,
    TextAreaField,
    DecimalField,
    IntegerField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    Optional,
    Length,
    NumberRange
)


class MedicamentoForm(FlaskForm):

    nombre = StringField(
        "Nombre del medicamento",
        validators=[
            DataRequired(message="El nombre es obligatorio."),
            Length(max=150)
        ]
    )

    descripcion = TextAreaField(
        "Descripción",
        validators=[Optional()]
    )

    concentracion = StringField(
        "Concentración",
        validators=[Optional(), Length(max=100)]
    )

    presentacion = StringField(
        "Presentación",
        validators=[Optional(), Length(max=100)]
    )

    precio_unitario = DecimalField(
        "Precio unitario",
        places=2,
        validators=[
            DataRequired(),
            NumberRange(min=0)
        ]
    )

    stock_actual = IntegerField(
        "Stock inicial",
        validators=[
            DataRequired(),
            NumberRange(min=0)
        ]
    )

    stock_minimo = IntegerField(
        "Stock mínimo",
        validators=[
            DataRequired(),
            NumberRange(min=0)
        ]
    )

    submit = SubmitField("Guardar medicamento")

