import bcrypt
import mysql.connector
from conexionBD import cursor


class Usuarios:
    @staticmethod
    def iniciar_sesion(usuario, contrasena):
        if cursor is None:
            return None
        try:
            cursor.execute(
                "SELECT id_usuario, usuario, contrasena_hash, rol "
                "FROM usuarios WHERE usuario=%s AND activo=1",
                (usuario,)
            )
            datos = cursor.fetchone()
            if datos and bcrypt.checkpw(
                contrasena.encode("utf-8"), datos[2].encode("utf-8")
            ):
                return {"id": datos[0], "usuario": datos[1], "rol": datos[3]}
            return None
        except (mysql.connector.Error, ValueError) as error:
            print("Error al iniciar sesión:", error)
            return None
