
from flask_wtf import FlaskForm
from wtforms import TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length


class RecetaForm(FlaskForm):

    indicaciones_generales = TextAreaField(
        "Indicaciones generales",
        validators=[
            DataRequired(
                message="Las indicaciones generales son obligatorias."
            ),
            Length(
                min=3,
                max=5000,
                message="Las indicaciones deben tener entre 3 y 5000 caracteres."
            )
        ]
    )

    submit = SubmitField("Guardar receta")
