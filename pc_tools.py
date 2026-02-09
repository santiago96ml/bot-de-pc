import subprocess
import os
import platform

def open_application(app_name):
    """
    Attempts to open an application by name.
    """
    try:
        system = platform.system()
        if system == "Windows":
            # Start allows opening by registered name (e.g. "winword", "notepad")
            subprocess.Popen(f"start {app_name}", shell=True)
        elif system == "Darwin": # macOS
            subprocess.Popen(["open", "-a", app_name])
        else: # Linux
            subprocess.Popen([app_name])
            
        return f"Comando enviado para abrir: {app_name}"
    except Exception as e:
        return f"Error al abrir la aplicación: {str(e)}"

def write_file(file_path, content, mode='w'):
    """
    Writes or appends content to a file.
    """
    try:
        with open(file_path, mode, encoding='utf-8') as f:
            f.write(content)
        return f"Archivo guardado exitosamente: {file_path}"
    except Exception as e:
        return f"Error al guardar archivo: {str(e)}"

def read_file(file_path):
    """
    Reads content from a file.
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        return f"Error al leer archivo: {str(e)}"
