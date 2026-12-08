
from datetime import datetime, timezone
from app.extensions import db


class Receta(db.Model):
    __tablename__ = "recetas"

    id_receta = db.Column(db.Integer, primary_key=True)

    id_consulta = db.Column(
        db.Integer,
        db.ForeignKey("consultas.id_consulta"),
        nullable=False
    )

    indicaciones_generales = db.Column(db.Text)

    fecha_emision = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    estado = db.Column(
        db.String(20),
        default="ACTIVA",
        nullable=False
    )

    consulta = db.relationship("Consulta", backref="recetas")

    __table_args__ = (
        db.CheckConstraint(
            "estado IN ('ACTIVA', 'ANULADA', 'FINALIZADA')",
            name="ck_receta_estado"
        ),
    )

    def __repr__(self):
        return f"<Receta {self.id_receta}>"
