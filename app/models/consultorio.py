
from app.extensions import db


class Consultorio(db.Model):
    __tablename__ = "consultorios"

    id_consultorio = db.Column(db.Integer, primary_key=True)

    nombre = db.Column(db.String(100), unique=True, nullable=False)
    ubicacion = db.Column(db.String(150))
    descripcion = db.Column(db.Text)

    activo = db.Column(db.Boolean, default=True, nullable=False)

    def __repr__(self):
        return f"<Consultorio {self.nombre}>"
