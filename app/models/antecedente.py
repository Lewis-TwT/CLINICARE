
from datetime import datetime, timezone
from app.extensions import db


class AntecedenteMedico(db.Model):
    __tablename__ = "antecedentes_medicos"

    id_antecedente = db.Column(db.Integer, primary_key=True)

    id_paciente = db.Column(
        db.Integer,
        db.ForeignKey("pacientes.id_paciente"),
        nullable=False
    )

    tipo = db.Column(db.String(50), nullable=False)
    descripcion = db.Column(db.Text, nullable=False)

    fecha_registro = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    id_usuario_registro = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id_usuario")
    )

    paciente = db.relationship("Paciente")
    usuario = db.relationship("Usuario")

    def __repr__(self):
        return f"<AntecedenteMedico {self.id_antecedente}>"
