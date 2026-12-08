
from datetime import datetime, timezone
from app.extensions import db


class Paciente(db.Model):
    __tablename__ = "pacientes"

    id_paciente = db.Column(db.Integer, primary_key=True)

    numero_documento = db.Column(
        db.String(30),
        unique=True,
        nullable=False
    )

    nombres = db.Column(db.String(100), nullable=False)
    apellidos = db.Column(db.String(100), nullable=False)

    fecha_nacimiento = db.Column(db.Date)

    sexo = db.Column(db.String(20))

    telefono = db.Column(db.String(20))
    email = db.Column(db.String(150))
    direccion = db.Column(db.String(250))

    contacto_emergencia = db.Column(db.String(150))
    telefono_emergencia = db.Column(db.String(20))

    activo = db.Column(
        db.Boolean,
        default=True,
        nullable=False
    )

    fecha_registro = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    def __repr__(self):
        return f"<Paciente {self.numero_documento}>"
