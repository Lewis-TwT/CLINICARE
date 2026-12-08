
from datetime import datetime, timezone
from app.extensions import db


class Pago(db.Model):
    __tablename__ = "pagos"

    id_pago = db.Column(db.Integer, primary_key=True)

    id_paciente = db.Column(
        db.Integer,
        db.ForeignKey("pacientes.id_paciente"),
        nullable=False
    )

    id_consulta = db.Column(
        db.Integer,
        db.ForeignKey("consultas.id_consulta")
    )

    id_usuario = db.Column(
        db.Integer,
        db.ForeignKey("usuarios.id_usuario"),
        nullable=False
    )

    monto = db.Column(db.Numeric(10, 2), nullable=False)

    metodo_pago = db.Column(db.String(30), nullable=False)

    estado = db.Column(
        db.String(20),
        default="PAGADO",
        nullable=False
    )

    referencia = db.Column(db.String(100))

    fecha_pago = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    paciente = db.relationship("Paciente")
    consulta = db.relationship("Consulta")
    usuario = db.relationship("Usuario")

    __table_args__ = (
        db.CheckConstraint(
            "monto > 0",
            name="ck_pago_monto"
        ),
        db.CheckConstraint(
            "metodo_pago IN ('EFECTIVO', 'TARJETA', 'TRANSFERENCIA')",
            name="ck_pago_metodo"
        ),
        db.CheckConstraint(
            "estado IN ('PAGADO', 'PENDIENTE', 'ANULADO')",
            name="ck_pago_estado"
        ),
    )

    def __repr__(self):
        return f"<Pago {self.id_pago}>"
