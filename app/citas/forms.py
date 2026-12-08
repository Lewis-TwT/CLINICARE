
from flask_wtf import FlaskForm
from wtforms import (
    SelectField,
    TimeField,
    DateField,
    StringField,
    TextAreaField,
    SubmitField
)
from wtforms.validators import (
    DataRequired,
    InputRequired,
    ValidationError,
    Length,
    Optional
)


class HorarioMedicoForm(FlaskForm):

    id_medico = SelectField(
        "Médico",
        coerce=int,
        validators=[
            DataRequired(message="Selecciona un médico.")
        ]
    )

    dia_semana = SelectField(
        "Día de la semana",
        coerce=int,
        choices=[
            (0, "Lunes"),
            (1, "Martes"),
            (2, "Miércoles"),
            (3, "Jueves"),
            (4, "Viernes"),
            (5, "Sábado"),
            (6, "Domingo")
        ],
        validators=[
            InputRequired(message="Selecciona un día.")
        ]
    )

    hora_inicio = TimeField(
        "Hora de inicio",
        format="%H:%M",
        validators=[
            DataRequired(message="La hora de inicio es obligatoria.")
        ]
    )

    hora_fin = TimeField(
        "Hora de finalización",
        format="%H:%M",
        validators=[
            DataRequired(message="La hora de finalización es obligatoria.")
        ]
    )

    submit = SubmitField("Guardar horario")

    def validate_hora_fin(self, field):

        if (
            self.hora_inicio.data
            and field.data
            and field.data <= self.hora_inicio.data
        ):
            raise ValidationError(
                "La hora de finalización debe ser posterior a la hora de inicio."
            )


class CitaForm(FlaskForm):

    id_paciente = SelectField(
        "Paciente",
        coerce=int,
        validators=[
            DataRequired(message="Selecciona un paciente.")
        ]
    )

    id_medico = SelectField(
        "Médico",
        coerce=int,
        validators=[
            DataRequired(message="Selecciona un médico.")
        ]
    )

    id_consultorio = SelectField(
        "Consultorio",
        coerce=int,
        validators=[
            DataRequired(message="Selecciona un consultorio.")
        ]
    )

    fecha = DateField(
        "Fecha de la cita",
        format="%Y-%m-%d",
        validators=[
            DataRequired(message="La fecha es obligatoria.")
        ]
    )

    hora = TimeField(
        "Hora de la cita",
        format="%H:%M",
        validators=[
            DataRequired(message="La hora es obligatoria.")
        ]
    )

    motivo = StringField(
        "Motivo de la cita",
        validators=[
            Optional(),
            Length(
                max=250,
                message="El motivo no puede superar los 250 caracteres."
            )
        ]
    )

    observaciones = TextAreaField(
        "Observaciones",
        validators=[Optional()]
    )

    submit = SubmitField("Guardar cita")
