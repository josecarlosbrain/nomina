# Nota: Retroactivos vinculados a periodo

**Fecha**: 2026-04-25

## Requerimiento

1. Al registrar un aumento con retroactivo, especificar en qué quincena/periodo se paga el retroactivo
2. Al liquidar un período (ejecutar pre-nómina), el motor debe:
   - Buscar retroactivos asignados a ese período
   - Calcularlos automáticamente
   - Incluirlos como concepto en la nómina del empleado
   - Recalcular todas las bases afectadas (IBC, parafiscales, etc.)

## Impacto

- **M21 Aumentos**: Agregar campo `periodo_pago_retroactivo_id` al registro de aumento
- **M17 Periodo**: Al ejecutar pre-nómina, consultar aumentos con retroactivo asignados a este periodo
- **M02 Motor**: Inyectar concepto RETROACTIVO al contexto de cálculo del empleado antes de evaluar fórmulas
