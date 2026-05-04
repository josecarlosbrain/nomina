# Unit of Work Dependencies — Ciclo 2: Gestion Humana

## Dependency Matrix

```
              DEPENDS ON -->
              G1S1  G1S2  G1S3  G1S4  G1S5  G2S1  G2S2  G2S3  G3S1  G3S2
Unit-G1S1      -                                                        
Unit-G1S2            -                                                  
Unit-G1S3                   -                                           
Unit-G1S4     (*)                 -                                     
Unit-G1S5     (*)               (*)    -                                
Unit-G2S1                                    -                          
Unit-G2S2                                   (*)    -                    
Unit-G2S3                                          (*)    -             
Unit-G3S1                                                       -      
Unit-G3S2     (*)   (*)   (*)   (*)   (*)   (*)   (*)   (*)   (*)   -  
```

Leyenda:
- `-` = self
- `(*)` = dependency (cross-reference, not blocking — can use interfaces/stubs)

## Dependency Details

### Hard Dependencies (must build first)
| Unit | Depends On | Reason |
|---|---|---|
| Unit-G1S4 | Unit-G1S1 | C-EVALUACION necesita C-STORAGE (ya creado en G1S1) |
| Unit-G1S5 | Unit-G1S4 | C-MANUAL-FUNCIONES usa C-CATALOGO-COMPETENCIA (creado en G1S4) |

### Soft Dependencies (cross-references, can use interfaces)
| Unit | Cross-refs | Reason |
|---|---|---|
| Unit-G1S5 | Unit-G1S1 | Validacion de requisitos usa HojaVidaService — interface |
| Unit-G2S2 | Unit-G2S1 | Organigrama usa C-SEDE — interface |
| Unit-G2S3 | Unit-G2S2 | PlantaCargos usa C-ORGANIGRAMA — interface |
| Unit-G3S2 | All units | Reportes lee datos de todos los modulos — read-only |

### No Dependencies (can build in any order)
| Unit | Status |
|---|---|
| Unit-G1S1 | Independent (solo depende de M01 existente + S3) |
| Unit-G1S2 | Independent (solo extiende M03 existente) |
| Unit-G1S3 | Independent (solo depende de M01 existente) |
| Unit-G2S1 | Independent (solo depende de M31 existente) |
| Unit-G3S1 | Independent (workflow generico, notificaciones generico) |

## Execution Order Optimo

```
Fase 1 (parallelizable):
  Unit-G1S1  (Hoja Vida + Expediente + Storage)
  Unit-G1S2  (Situaciones Admin)
  Unit-G1S3  (Seleccion + Dotacion)

Fase 2 (depende de G1S1):
  Unit-G1S4  (Evaluacion + Competencias)

Fase 3 (depende de G1S4):
  Unit-G1S5  (Manuales de Funciones)

Fase 4 (parallelizable):
  Unit-G2S1  (Calendario + Sedes + Entidad)
  Unit-G3S1  (Integraciones)

Fase 5 (depende de G2S1):
  Unit-G2S2  (Organigrama)

Fase 6 (depende de G2S2):
  Unit-G2S3  (Planta de Cargos)

Fase 7 (depende de todos):
  Unit-G3S2  (Reportes y BI)
```

## Integracion con Modulos Existentes (Ciclo 1)

| Modulo Existente | Units que lo usan | Tipo de uso |
|---|---|---|
| M01 (Maestros) | G1S1, G1S2, G1S3, G1S4, G2S1, G2S2, G2S3 | Persona, vinculacion, cargo (+ campos nuevos) |
| M03 (Encargos) | G1S2 | Extension directa (nuevos tipos, campos) |
| M08 (Vacaciones) | G1S2 | Link en vista unificada situaciones |
| M31 (Centros Costo) | G2S1, G2S2 | Asociacion sede-CC, dependencia-CC |
| M32 (Novedades) | G2S1 | Calendario festivos para horas extras |
