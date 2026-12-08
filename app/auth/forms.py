
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField
from wtforms.validators import DataRequired, Email, Length


class LoginForm(FlaskForm):
    email = StringField(
        "Correo electrónico",
        validators=[
            DataRequired(message="Ingresa tu correo electrónico."),
            Email(message="Ingresa un correo electrónico válido."),
            Length(max=150)
        ]
    )

    password = PasswordField(
        "Contraseña",
        validators=[
            DataRequired(message="Ingresa tu contraseña.")
        ]
    )

    submit = SubmitField("Iniciar sesión")
