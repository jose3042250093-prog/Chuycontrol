import mysql.connector

# Modifica estos datos solamente si tu configuración de XAMPP es diferente.
try:
    conexion = mysql.connector.connect(
        host="127.0.0.1", user="root", password="", database="bd_chuycontrol"
    )
    cursor = conexion.cursor(buffered=True)
except mysql.connector.Error as error:
    conexion = None
    cursor = None
    print("No se pudo conectar con MySQL:", error)
