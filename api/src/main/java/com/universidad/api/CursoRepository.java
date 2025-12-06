package com.universidad.api;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;
import java.util.Optional;

@Repository
public interface CursoRepository extends JpaRepository<Curso, Long> {
    // Método personalizado para buscar por nombre (requerido para el PUT)
    Optional<Curso> findByNombre(String nombre);
}
