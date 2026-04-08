# src/time_utils.py

from datetime import datetime, timedelta

def _validate_time_input(time_str: str, param_name: str):
    if not isinstance(time_str, str):
        raise TypeError(f"El parámetro '{param_name}' debe ser una cadena de texto (str).")
    if len(time_str) != 5 or time_str[2] != ":":
        raise ValueError(f"El parámetro '{param_name}' debe seguir el formato estricto HH:MM (ej. 08:00).")


def calculate_duration(start: str, end: str) -> int:
    """
    Calcula la duración en minutos entre dos horas en formato HH:MM.
    Permite cruces de medianoche si la duración resultante está entre 30 minutos y 8 horas.
    Lanza ValueError si el fin es anterior al inicio y no es un cruce de medianoche válido.
    """
    _validate_time_input(start, "start")
    _validate_time_input(end, "end")

    fmt = "%H:%M"
    try:
        start_dt = datetime.strptime(start, fmt)
        end_dt = datetime.strptime(end, fmt)
    except ValueError:
        raise ValueError("Valores de hora fuera de rango. Asegúrate de usar HH:MM entre 00:00 y 23:59.")

    # Calcula la duración bruta en minutos
    raw_duration_minutes = int((end_dt - start_dt).total_seconds() / 60)

    if raw_duration_minutes >= 0:
        # Caso normal: la hora de fin es igual o posterior a la de inicio en el mismo "día"
        return raw_duration_minutes
    else:
        # La hora de fin es anterior a la de inicio. Esto podría ser un cruce de medianoche
        # o un rango de tiempo inválido hacia atrás.
        # Asumimos que es un cruce de medianoche añadiendo 24 horas (1440 minutos) al contexto de la hora de fin.
        duration_with_midnight_crossing = int(((end_dt + timedelta(days=1)) - start_dt).total_seconds() / 60)

        # El prompt indica: "permita los pasos de medianoche simpre que la duración esté entre 30 minutos y 8 horas."
        # Y "Casos que no crucen la media noche y den un resultado negativo no deberían estar permitidos."
        # Si la duración calculada asumiendo un cruce de medianoche cae dentro del rango de turno válido
        # (30 a 480 minutos), entonces se considera un cruce de medianoche válido.
        if 30 <= duration_with_midnight_crossing <= 480:
            return duration_with_midnight_crossing
        else:
            # Este caso significa:
            # 1. La hora de fin es anterior a la de inicio (raw_duration_minutes es negativo).
            # 2. Incluso cuando se trata como un cruce de medianoche, la duración está fuera del rango
            #    de turno válido (30-480 min).
            #    (ej. 10:00 a 09:00, que serían 23 horas si cruza, o 23:50 a 00:05, que son 15 min si cruza)
            # Según el prompt, tales casos (que de otro modo serían negativos o inválidos) no deberían permitirse.
            raise ValueError(
                f"La hora de fin '{end}' es anterior a la hora de inicio '{start}' y no representa un turno válido que cruza la medianoche (duración fuera de rango)."
            )


def is_valid_shift(start: str, end: str) -> bool:
    """
    Un turno es válido si dura entre 30 minutos y 8 horas
    """
    try:
        duration = calculate_duration(start, end)
        # La función calculate_duration ahora maneja la validez de los cruces de medianoche
        # lanzando un ValueError si están fuera del rango de 30-480 min.
        # Por lo tanto, aquí solo necesitamos verificar la duración para los casos que no cruzan la medianoche.
        return 30 <= duration <= 480
    except ValueError:
        # Si calculate_duration lanza un ValueError, significa que las horas de entrada
        # representan un tiempo hacia atrás inválido o un cruce de medianoche inválido.
        # En cualquier caso, no es un turno válido.
        return False