from getpass import getpass
import bcrypt
import mysql.connector
from conexionBD import conexion, cursor


def crear_admin():
    if conexion is None:
        print("Primero inicia MySQL en XAMPP e importa sql/base.sql")
        return

    try:
        cursor.execute("SELECT COUNT(*) FROM usuarios WHERE rol='administrador'")
        if cursor.fetchone()[0] > 0:
            print("Ya existe un administrador. No se creará otro desde este script.")
            return

        usuario = input("Usuario administrador: ").strip()
        clave = getpass("Contraseña (mínimo 8 caracteres): ")
        if not usuario or len(clave) < 8:
            print("Es necesario indicar usuario y contraseña de mínimo 8 caracteres.")
            return

        # La contraseña se almacena cifrada mediante un hash, nunca en texto plano.
        clave_hash = bcrypt.hashpw(clave.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")
        cursor.execute(
            "INSERT INTO usuarios (usuario,contrasena_hash,rol,activo) "
            "VALUES (%s,%s,'administrador',1)",
            (usuario, clave_hash)
        )
        conexion.commit()
        print("Administrador registrado correctamente.")
    except mysql.connector.Error as error:
        conexion.rollback()
        print("No se pudo registrar el administrador:", error)


if __name__ == "__main__":
    crear_admin()
