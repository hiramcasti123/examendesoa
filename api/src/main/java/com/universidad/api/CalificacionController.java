package com.universidad.api;

import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/calificaciones")
public class CalificacionController {

    @Autowired
    private CalificacionRepository calificacionRepository;

    /**
     * GET /api/calificaciones
     * Obtiene todas las calificaciones
     */
    @GetMapping
    public ResponseEntity<List<Calificacion>> listarCalificaciones() {
        List<Calificacion> calificaciones = calificacionRepository.findAll();
        return ResponseEntity.ok(calificaciones);
    }

    /**
     * POST /api/calificaciones
     * Guarda una nueva calificación
     */
    @PostMapping
    public ResponseEntity<Calificacion> guardarCalificacion(@RequestBody Calificacion calificacion) {
        Calificacion nuevaCalificacion = calificacionRepository.save(calificacion);
        return ResponseEntity.status(HttpStatus.CREATED).body(nuevaCalificacion);
    }
}
