
from datetime import datetime, timezone
from app.extensions import db


class Cita(db.Model):
    __tablename__ = "citas"

    id_cita = db.Column(db.Integer, primary_key=True)

    id_paciente = db.Column(
        db.Integer,
        db.ForeignKey("pacientes.id_paciente"),
        nullable=False
    )

    id_medico = db.Column(
        db.Integer,
        db.ForeignKey("medicos.id_medico"),
        nullable=False
    )

    id_consultorio = db.Column(
        db.Integer,
        db.ForeignKey("consultorios.id_consultorio"),
        nullable=False
    )

    fecha_hora = db.Column(
        db.DateTime(timezone=True),
        nullable=False
    )

    motivo = db.Column(db.String(250))

    estado = db.Column(
        db.String(20),
        default="PROGRAMADA",
        nullable=False
    )

    observaciones = db.Column(db.Text)

    fecha_creacion = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    paciente = db.relationship("Paciente")
    medico = db.relationship("Medico")
    consultorio = db.relationship("Consultorio")

    __table_args__ = (
        db.CheckConstraint(
            "estado IN ('PROGRAMADA', 'CONFIRMADA', 'ATENDIDA', 'CANCELADA', 'AUSENTE')",
            name="ck_cita_estado"
        ),
    )

    def __repr__(self):
        return f"<Cita {self.id_cita}>"
