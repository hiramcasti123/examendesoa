-- Script SQL para migrar de Calificaciones a Cursos
-- Base de datos: universidad_db

-- Usar la base de datos
USE universidad_db;

-- Eliminar la tabla de calificaciones (si existe)
DROP TABLE IF EXISTS calificaciones;

-- Crear la tabla de cursos
CREATE TABLE cursos (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(255) NOT NULL UNIQUE,
    fecha_inicio VARCHAR(255),
    creditos INT
);

-- Insertar datos de prueba (opcional)
INSERT INTO cursos (nombre, fecha_inicio, creditos) VALUES
('Programación Java', '2025-01-15', 8),
('Base de Datos', '2025-02-01', 6),
('Desarrollo Web', '2025-03-10', 7);

-- Verificar que la tabla se creó correctamente
SELECT * FROM cursos;
