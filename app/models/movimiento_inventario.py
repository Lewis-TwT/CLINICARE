
from datetime import datetime, timezone
from app.extensions import db


class MovimientoInventario(db.Model):
    __tablename__ = "movimientos_inventario"

    id_movimiento = db.Column(db.Integer, primary_key=True)

    id_medicamento = db.Column(
        db.Integer,
        db.ForeignKey("medicamentos.id_medicamento"),
        nullable=False
    )

    id_usuario = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id_usuario"),
        nullable=False
    )

    tipo = db.Column(db.String(20), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)

    motivo = db.Column(db.String(250))

    fecha_movimiento = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    medicamento = db.relationship("Medicamento")
    usuario = db.relationship("Usuario")

    __table_args__ = (
        db.CheckConstraint(
            "tipo IN ('ENTRADA', 'SALIDA', 'AJUSTE')",
            name="ck_movimiento_tipo"
        ),
        db.CheckConstraint(
            "cantidad > 0",
            name="ck_movimiento_cantidad"
        ),
    )

    def __repr__(self):
        return f"<MovimientoInventario {self.id_movimiento}>"
