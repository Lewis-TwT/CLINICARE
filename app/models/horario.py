
from app.extensions import db


class HorarioMedico(db.Model):
    __tablename__ = "horarios_medicos"

    id_horario = db.Column(db.Integer, primary_key=True)

    id_medico = db.Column(
        db.Integer,
        db.ForeignKey("medicos.id_medico"),
        nullable=False
    )

    dia_semana = db.Column(db.SmallInteger, nullable=False)
    hora_inicio = db.Column(db.Time, nullable=False)
    hora_fin = db.Column(db.Time, nullable=False)

    activo = db.Column(db.Boolean, default=True, nullable=False)

    medico = db.relationship("Medico")

    __table_args__ = (
        db.CheckConstraint(
            "dia_semana BETWEEN 0 AND 6",
            name="ck_horario_dia"
        ),
        db.CheckConstraint(
            "hora_fin > hora_inicio",
            name="ck_horario_horas"
        ),
    )

    def __repr__(self):
        return f"<HorarioMedico {self.id_medico}>"
