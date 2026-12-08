
from app.extensions import db


class Medicamento(db.Model):
    __tablename__ = "medicamentos"

    id_medicamento = db.Column(db.Integer, primary_key=True)

    nombre = db.Column(db.String(150), nullable=False)
    descripcion = db.Column(db.Text)
    concentracion = db.Column(db.String(100))
    presentacion = db.Column(db.String(100))

    precio_unitario = db.Column(
        db.Numeric(10, 2),
        nullable=False,
        default=0
    )

    stock_actual = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    stock_minimo = db.Column(
        db.Integer,
        nullable=False,
        default=5
    )

    activo = db.Column(db.Boolean, default=True, nullable=False)

    __table_args__ = (
        db.CheckConstraint(
            "precio_unitario >= 0",
            name="ck_medicamento_precio"
        ),
        db.CheckConstraint(
            "stock_actual >= 0",
            name="ck_medicamento_stock"
        ),
        db.CheckConstraint(
            "stock_minimo >= 0",
            name="ck_medicamento_stock_minimo"
        ),
    )

    def __repr__(self):
        return f"<Medicamento {self.nombre}>"
