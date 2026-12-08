
from datetime import datetime, timezone
from flask_login import UserMixin

from app.extensions import db, bcrypt


class Usuario(UserMixin, db.Model):
    __tablename__ = "usuarios"

    id_usuario = db.Column(db.Integer, primary_key=True)

    nombres = db.Column(db.String(100), nullable=False)
    apellidos = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

    id_rol = db.Column(
        db.Integer,
        db.ForeignKey("roles.id_rol"),
        nullable=False
    )

    activo = db.Column(db.Boolean, default=True, nullable=False)

    ultimo_acceso = db.Column(db.DateTime(timezone=True))

    fecha_creacion = db.Column(
        db.DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    rol = db.relationship(
        "Rol",
        back_populates="usuarios"
    )

    @property
    def is_active(self):
        return self.activo

    def get_id(self):
        return str(self.id_usuario)

    def establecer_password(self, password):
        self.password_hash = bcrypt.generate_password_hash(
            password
        ).decode("utf-8")

    def verificar_password(self, password):
        return bcrypt.check_password_hash(
            self.password_hash,
            password
        )

    def __repr__(self):
        return f"<Usuario {self.email}>"
