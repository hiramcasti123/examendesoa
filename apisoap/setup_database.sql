-- ============================================================================
-- Script SQL para crear la Base de Datos y Tabla de Alumnos
-- Base de Datos: universidad_db
-- Tabla: alumnos
-- ============================================================================

-- Crear la base de datos (si no existe)
CREATE DATABASE IF NOT EXISTS universidad_db;

-- Usar la base de datos
USE universidad_db;

-- Eliminar la tabla si existe (para empezar limpio)
DROP TABLE IF EXISTS alumnos;

-- Crear la tabla alumnos
CREATE TABLE alumnos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    matricula VARCHAR(20) UNIQUE NOT NULL,
    carrera VARCHAR(100) NOT NULL,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Insertar datos de ejemplo (opcional)
INSERT INTO alumnos (nombre, matricula, carrera) VALUES
('Juan Pérez García', '12345', 'Ingeniería en Sistemas'),
('María González López', '67890', 'Ingeniería Industrial'),
('Carlos Rodríguez Martínez', '11111', 'Ingeniería Civil'),
('Ana Sánchez Hernández', '22222', 'Arquitectura'),
('Luis Ramírez Torres', '33333', 'Ingeniería Mecánica');

-- Verificar que se crearon los datos
SELECT * FROM alumnos;

-- ============================================================================
-- Consultas útiles para pruebas
-- ============================================================================

-- Ver todos los alumnos
SELECT * FROM alumnos;

-- Buscar alumno por matrícula
SELECT * FROM alumnos WHERE matricula = '12345';

-- Contar total de alumnos
SELECT COUNT(*) as total_alumnos FROM alumnos;

-- Ver estructura de la tabla
DESCRIBE alumnos;
