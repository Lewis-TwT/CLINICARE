
from app.extensions import db


class Especialidad(db.Model):
    __tablename__ = "especialidades"

    id_especialidad = db.Column(db.Integer, primary_key=True)

    nombre = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    descripcion = db.Column(db.Text)

    activo = db.Column(
        db.Boolean,
        default=True,
        nullable=False
    )

    medicos = db.relationship(
        "Medico",
        back_populates="especialidad",
        lazy="select"
    )

    def __repr__(self):
        return f"<Especialidad {self.nombre}>"
