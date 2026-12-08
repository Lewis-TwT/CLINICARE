
from datetime import datetime, timezone
from app.extensions import db


class Consulta(db.Model):
    __tablename__ = "consultas"

    id_consulta = db.Column(db.Integer, primary_key=True)

    id_cita = db.Column(
        db.Integer,
        db.ForeignKey("citas.id_cita"),
        unique=True,
        nullable=False
    )

    motivo_consulta = db.Column(db.Text, nullable=False)
    sintomas = db.Column(db.Text)
    observaciones = db.Column(db.Text)

    diagnostico_registrado = db.Column(db.Text)
    tratamiento = db.Column(db.Text)

    peso = db.Column(db.Numeric(5, 2))
    altura = db.Column(db.Numeric(5, 2))
    presion_arterial = db.Column(db.String(20))
    temperatura = db.Column(db.Numeric(4, 1))

    fecha_consulta = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    cita = db.relationship("Cita")

    def __repr__(self):
        return f"<Consulta {self.id_consulta}>"
