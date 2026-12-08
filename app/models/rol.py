
from datetime import datetime, timezone
from app.extensions import db


class Rol(db.Model):
    __tablename__ = "roles"

    id_rol = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    descripcion = db.Column(db.String(200))
    activo = db.Column(db.Boolean, default=True, nullable=False)
    fecha_creacion = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    usuarios = db.relationship(
        "Usuario",
        back_populates="rol",
        lazy="select"
    )

    def __repr__(self):
        return f"<Rol {self.nombre}>"

