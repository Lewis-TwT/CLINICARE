
from flask_wtf import FlaskForm

from wtforms import (
    SelectField,
    DecimalField,
    StringField,
    SubmitField
)

from wtforms.validators import (
    DataRequired,
    Optional,
    NumberRange,
    Length
)


class PagoForm(FlaskForm):

    id_paciente = SelectField(
        "Paciente",
        coerce=int,
        validators=[
            DataRequired(message="Selecciona un paciente.")
        ]
    )

    id_consulta = SelectField(
        "Consulta asociada",
        coerce=lambda valor: int(valor) if valor else None,
        validators=[
            Optional()
        ]
    )

    monto = DecimalField(
        "Monto del pago",
        places=2,
        validators=[
            DataRequired(message="El monto es obligatorio."),
            NumberRange(
                min=0.01,
                message="El monto debe ser mayor que cero."
            )
        ]
    )

    metodo_pago = SelectField(
        "Método de pago",
        choices=[
            ("EFECTIVO", "Efectivo"),
            ("TARJETA", "Tarjeta"),
            ("TRANSFERENCIA", "Transferencia")
        ],
        validators=[
            DataRequired()
        ]
    )

    referencia = StringField(
        "Referencia o comprobante",
        validators=[
            Optional(),
            Length(max=100)
        ]
    )

    submit = SubmitField("Registrar pago")
