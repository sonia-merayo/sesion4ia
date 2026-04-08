import pytest
import sqlite3
import tempfile
import os
from src.sesion_4.task_repository import init_db, add_task, get_all_tasks, get_tasks_by_status

@pytest.fixture
def temp_db_path():
    """
    Fixture que crea una base de datos SQLite temporal para cada test
    y la elimina después de la ejecución del test.
    """
    # Usar tempfile para crear un archivo temporal que servirá como base de datos
    # named=False para que tempfile.mkstemp devuelva solo el descriptor de archivo y el nombre
    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd) # Cerrar el descriptor de archivo inmediatamente
    
    init_db(path) # Inicializar la estructura de la base de datos
    yield path    # Proporcionar la ruta de la base de datos al test
    
    os.remove(path) # Eliminar el archivo de la base de datos después del test

def test_init_db_creates_table(temp_db_path):
    """
    Verifica que init_db crea la tabla 'tasks' correctamente.
    """
    conn = sqlite3.connect(temp_db_path)
    cursor = conn.cursor()
    cursor.execute("PRAGMA table_info(tasks)")
    columns = cursor.fetchall()
    conn.close()
    
    assert len(columns) == 3
    assert columns[0][1] == "id"
    assert columns[1][1] == "title"
    assert columns[2][1] == "status"

def test_add_task_and_get_all_tasks(temp_db_path):
    """
    Verifica la inserción de una tarea y su posterior recuperación.
    """
    add_task("Comprar leche", "pending", temp_db_path)
    tasks = get_all_tasks(temp_db_path)
    
    assert len(tasks) == 1
    assert tasks[0][1] == "Comprar leche"
    assert tasks[0][2] == "pending"

def test_get_tasks_by_status_filters_correctly(temp_db_path):
    """
    Verifica que get_tasks_by_status filtra las tareas por estado.
    """
    add_task("Estudiar Pytest", "pending", temp_db_path)
    add_task("Hacer la compra", "completed", temp_db_path)
    add_task("Pasear al perro", "pending", temp_db_path)
    
    pending_tasks = get_tasks_by_status("pending", temp_db_path)
    assert len(pending_tasks) == 2
    assert all(task[2] == "pending" for task in pending_tasks)

def test_add_task_empty_title_fails(temp_db_path):
    """
    Verifica que no se pueden añadir tareas con títulos vacíos.
    Este test fallará hasta que se implemente la validación en add_task.
    """
    # Act: Intentar añadir una tarea con título vacío
    add_task("", "pending", temp_db_path)
    
    # Assert: Verificar que la tarea no fue añadida (o que se lanzó una excepción)
    # Actualmente, add_task permitirá el título vacío, por lo que este assert fallará.
    # La expectativa es que, una vez implementada la validación, se lance un ValueError.
    tasks = get_all_tasks(temp_db_path)
    assert len(tasks) == 0, "Se añadió una tarea con título vacío, lo cual no debería ocurrir."

def test_add_task_invalid_status_fails(temp_db_path):
    """
    Verifica que no se pueden añadir tareas con estados no válidos.
    Este test fallará hasta que se implemente la validación en add_task.
    """
    # Act: Intentar añadir una tarea con un estado no válido
    add_task("Tarea con estado inválido", "invalid_status", temp_db_path)
    
    # Assert: Verificar que la tarea no fue añadida (o que se lanzó una excepción)
    # Actualmente, add_task permitirá el estado inválido, por lo que este assert fallará.
    # La expectativa es que, una vez implementada la validación, se lance un ValueError.
    tasks = get_all_tasks(temp_db_path)
    assert len(tasks) == 0, "Se añadió una tarea con estado inválido, lo cual no debería ocurrir."