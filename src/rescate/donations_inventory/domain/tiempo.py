"""Hora de Colombia y fin de la fecha límite (research R4).

Colombia no tiene horario de verano: un desfase fijo de UTC−5 da el mismo resultado que
`America/Bogota` sin depender de `tzdata`. La fecha límite vale hasta el final de su día
en Colombia; la hora de corte sigue `[PENDIENTE: equipo]` en domain.md §7 y, si cambia,
solo cambia `limite_utc`.
"""

from datetime import UTC, date, datetime, time, timedelta, timezone

COLOMBIA = timezone(timedelta(hours=-5), "COT")


def limite_utc(fecha: date) -> datetime:
    """Instante en UTC en que termina `fecha` en Colombia."""
    return datetime.combine(fecha + timedelta(days=1), time(0), COLOMBIA).astimezone(UTC)
