
from flask_wtf import FlaskForm

from wtforms import (
    SelectField,
    TextAreaField,
    SubmitField
)

from wtforms.validators import (
    DataRequired,
    Length
)


class AntecedenteForm(FlaskForm):

    tipo = SelectField(
        "Tipo de antecedente",
        choices=[
            ("ALERGIA", "Alergias"),
            ("PERSONAL", "Antecedentes personales"),
            ("FAMILIAR", "Antecedentes familiares"),
            ("QUIRURGICO", "Antecedentes quirúrgicos"),
            ("MEDICAMENTO", "Medicamentos habituales"),
            ("OTRO", "Otros antecedentes")
        ],
        validators=[
            DataRequired(message="Selecciona un tipo de antecedente.")
        ]
    )

    descripcion = TextAreaField(
        "Descripción del antecedente",
        validators=[
            DataRequired(
                message="La descripción del antecedente es obligatoria."
            ),
            Length(
                min=3,
                max=5000,
                message="La descripción debe tener entre 3 y 5000 caracteres."
            )
        ]
    )

    submit = SubmitField("Guardar antecedente")
