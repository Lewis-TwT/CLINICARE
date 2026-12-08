
from app.extensions import db


class Medico(db.Model):
    __tablename__ = "medicos"

    id_medico = db.Column(db.Integer, primary_key=True)

    id_usuario = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id_usuario"),
        unique=True,
        nullable=False
    )

    id_especialidad = db.Column(
        db.Integer,
        db.ForeignKey("especialidades.id_especialidad"),
        nullable=False
    )

    numero_licencia = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    telefono = db.Column(db.String(20))

    usuario = db.relationship("Usuario")

    especialidad = db.relationship(
        "Especialidad",
        back_populates="medicos"
    )

    def __repr__(self):
        return f"<Medico {self.numero_licencia}>"
