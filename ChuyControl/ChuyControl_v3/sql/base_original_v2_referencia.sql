-- ChuyControl v0.1 | Importar en phpMyAdmin o MariaDB (XAMPP).
-- Dos tablas relacionadas, como requiere el manual.
CREATE DATABASE IF NOT EXISTS bd_chuycontrol
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE bd_chuycontrol;

CREATE TABLE IF NOT EXISTS usuarios (
    id_usuario INT AUTO_INCREMENT PRIMARY KEY,
    usuario VARCHAR(50) NOT NULL UNIQUE,
    contrasena_hash VARCHAR(255) NOT NULL,
    rol ENUM('administrador', 'empleado') NOT NULL,
    activo TINYINT(1) NOT NULL DEFAULT 1
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS productos (
    id_producto INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    categoria VARCHAR(60) NOT NULL,
    precio_venta DECIMAL(10,2) NOT NULL,
    stock INT NOT NULL DEFAULT 0,
    stock_minimo INT NOT NULL DEFAULT 0,
    id_usuario_registro INT NOT NULL,
    FOREIGN KEY (id_usuario_registro) REFERENCES usuarios(id_usuario),
    CHECK (precio_venta >= 0),
    CHECK (stock >= 0),
    CHECK (stock_minimo >= 0)
) ENGINE=InnoDB;
