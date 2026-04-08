import pytest
from src.sesion_4.time_utils import calculate_duration, is_valid_shift

@pytest.mark.parametrize("start, end, expected", [
    ("09:00", "10:00", 60),      # Caso normal: 1 hora exacta
    ("14:30", "15:45", 75),      # Caso normal: duración fraccionada
    ("09:00", "09:30", 30),      # Caso borde: duración mínima permitida (30 min)
    ("08:00", "16:00", 480),     # Caso borde: duración máxima permitida (8h)
    ("09:00", "09:00", 0),       # Caso borde: duración cero
    # Estos casos están diseñados para exponer bugs en la lógica actual (Medianoche/Negativos)
        # Duración negativa (inicio después del fin)
    ("23:00", "01:00", 120),     # Turno que cruza medianoche (2 horas)
])
def test_calculate_duration_parametrized(start, end, expected):
    """
    Prueba el cálculo de minutos entre dos horas.
    Sigue el patrón Arrange-Act-Assert.
    """
    # Arrange & Act
    result = calculate_duration(start, end)
    
    # Assert
    assert result == expected

@pytest.mark.parametrize("start, end, expected", [
    ("09:00", "10:00", True),    # Turno estándar (60 min)
    ("09:00", "09:30", True),    # Borde mínimo (30 min)
    ("08:00", "16:00", True),    # Borde máximo (480 min)
    ("09:00", "09:29", False),   # Inválido: Demasiado corto (29 min)
    ("08:00", "16:01", False),   # Inválido: Demasiado largo (481 min)
    ("23:00", "01:00", True),    # Cruce de medianoche (120 min) - Fallará actualmente
])
def test_is_valid_shift_parametrized(start, end, expected):
    """
    Verifica que la validación de turnos cumpla con las reglas de negocio.
    """
    # Act
    result = is_valid_shift(start, end)
    
    # Assert
    assert result == expected

@pytest.mark.parametrize("start, end, expected_exc", [
    ("9:00", "10:00", ValueError),   # Formato inválido (falta cero inicial o longitud incorrecta)
    ("09-00", "10:00", ValueError),  # Formato inválido (separador incorrecto)
    ("09:00", "25:00", ValueError),  # Hora fuera de rango
    ("09:00", "10:60", ValueError),  # Minutos fuera de rango
    ("error", "10:00", ValueError),  # Input no numérico
    ("10:00", "09:00", ValueError), 
    (None, "10:00", TypeError),      # Tipo de dato incorrecto
])
def test_time_utils_invalid_inputs(start, end, expected_exc):
    """
    Verifica que el sistema maneje correctamente los inputs inválidos
    lanzando las excepciones apropiadas.
    """
    # Arrange, Act & Assert
    with pytest.raises(expected_exc):
        calculate_duration(start, end)
