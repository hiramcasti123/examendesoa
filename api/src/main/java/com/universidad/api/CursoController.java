package com.universidad.api;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.CrossOrigin;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;
import java.util.Optional;

@RestController
@RequestMapping("/api/cursos")
@CrossOrigin(origins = "*") // IMPORTANTE: Permite peticiones desde el Frontend HTML
public class CursoController {

    @Autowired
    private CursoRepository cursoRepository;

    /**
     * GET /api/cursos
     * Obtiene todos los cursos
     */
    @GetMapping
    public ResponseEntity<List<Curso>> listarCursos() {
        List<Curso> cursos = cursoRepository.findAll();
        return ResponseEntity.ok(cursos);
    }

    /**
     * POST /api/cursos
     * Guarda un nuevo curso
     */
    @PostMapping
    public ResponseEntity<Curso> guardarCurso(@RequestBody Curso curso) {
        Curso nuevoCurso = cursoRepository.save(curso);
        return ResponseEntity.status(HttpStatus.CREATED).body(nuevoCurso);
    }

    /**
     * PUT /api/cursos/editar
     * Edita la fechaInicio de un curso existente buscándolo por nombre o ID
     * Recibe JSON: { "nombre": "...", "fechaInicio": "..." } o { "id": 1,
     * "fechaInicio": "..." }
     */
    @PutMapping("/editar")
    public ResponseEntity<?> editarCurso(@RequestBody Curso cursoRequest) {
        Optional<Curso> cursoExistente;
        String criterio;

        // Buscar por ID si viene en el request, sino buscar por nombre
        if (cursoRequest.getId() != null) {
            cursoExistente = cursoRepository.findById(cursoRequest.getId());
            criterio = "ID '" + cursoRequest.getId() + "'";
        } else if (cursoRequest.getNombre() != null && !cursoRequest.getNombre().isEmpty()) {
            cursoExistente = cursoRepository.findByNombre(cursoRequest.getNombre());
            criterio = "nombre '" + cursoRequest.getNombre() + "'";
        } else {
            return ResponseEntity.status(HttpStatus.BAD_REQUEST)
                    .body("Error: Debe proporcionar 'nombre' o 'id' para buscar el curso");
        }

        if (cursoExistente.isPresent()) {
            // Si existe, actualizar la fechaInicio
            Curso curso = cursoExistente.get();
            curso.setFechaInicio(cursoRequest.getFechaInicio());
            Curso cursoActualizado = cursoRepository.save(curso);
            return ResponseEntity.ok(cursoActualizado);
        } else {
            // Si no existe, devolver error 404
            return ResponseEntity.status(HttpStatus.NOT_FOUND)
                    .body("Error: Curso con " + criterio + " no encontrado");
        }
    }
}
