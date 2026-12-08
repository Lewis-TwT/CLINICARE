
from datetime import datetime, timezone
from app.extensions import db


class Auditoria(db.Model):
    __tablename__ = "auditoria"

    id_auditoria = db.Column(db.Integer, primary_key=True)

    id_usuario = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id_usuario")
    )

    accion = db.Column(db.String(100), nullable=False)
    modulo = db.Column(db.String(100), nullable=False)

    descripcion = db.Column(db.Text)
    direccion_ip = db.Column(db.String(45))

    fecha = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    usuario = db.relationship("Usuario")

    def __repr__(self):
        return f"<Auditoria {self.id_auditoria}>"
