
import os
import sys

# Agregar la carpeta principal del proyecto a las rutas de Python
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

from getpass import getpass

from app import create_app
from app.extensions import db
from app.models import Rol, Usuario


app = create_app()


def inicializar():

    with app.app_context():

        roles = [
            ("ADMINISTRADOR", "Control total del sistema."),
            ("RECEPCIONISTA", "Gestiona pacientes y citas médicas."),
            ("MEDICO", "Gestiona consultas y registros clínicos."),
            ("FARMACIA", "Gestiona medicamentos e inventario."),
            ("CAJERO", "Gestiona pagos y operaciones económicas.")
        ]

        for nombre, descripcion in roles:
            rol = db.session.execute(
                db.select(Rol).filter_by(nombre=nombre)
            ).scalar_one_or_none()

            if not rol:
                db.session.add(
                    Rol(
                        nombre=nombre,
                        descripcion=descripcion,
                        activo=True
                    )
                )

        db.session.commit()

        rol_admin = db.session.execute(
            db.select(Rol).filter_by(nombre="ADMINISTRADOR")
        ).scalar_one()

        email = input("Correo del administrador: ").strip().lower()

        if not email:
            print("El correo es obligatorio.")
            return

        usuario_existente = db.session.execute(
            db.select(Usuario).filter_by(email=email)
        ).scalar_one_or_none()

        if usuario_existente:
            print("Ya existe un usuario con ese correo.")
            return

        nombres = input("Nombres: ").strip()
        apellidos = input("Apellidos: ").strip()

        if not nombres or not apellidos:
            print("Los nombres y apellidos son obligatorios.")
            return

        password = getpass("Contraseña del administrador: ")
        confirmar = getpass("Confirma la contraseña: ")

        if len(password) < 8:
            print("La contraseña debe tener al menos 8 caracteres.")
            return

        if password != confirmar:
            print("Las contraseñas no coinciden.")
            return

        administrador = Usuario(
            nombres=nombres,
            apellidos=apellidos,
            email=email,
            id_rol=rol_admin.id_rol,
            activo=True
        )

        administrador.establecer_password(password)

        db.session.add(administrador)
        db.session.commit()

        print("\nAdministrador creado correctamente.")
        print("Correo:", administrador.email)
        print("Roles del sistema:", len(roles))


if __name__ == "__main__":
    inicializar()
