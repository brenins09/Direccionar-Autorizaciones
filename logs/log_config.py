from pathlib import Path
import logging
from datetime import datetime

# === Base directory: carpeta raíz del proyecto ===
BASE_DIR = Path(__file__).resolve().parent.parent  # Asume que este script está en /src y subes al raíz

# === Crear carpetas si no existen ===
log_dir = BASE_DIR / 'logs'
log_dir.mkdir(parents=True, exist_ok=True)

ejecucion_dir = log_dir / 'ejecucion'
ejecucion_dir.mkdir(exist_ok=True)

incidencias_dir = log_dir / 'incidencias'
incidencias_dir.mkdir(exist_ok=True)

notificaciones_dir = log_dir / 'notificaciones'
notificaciones_dir.mkdir(exist_ok=True)

# === Logger para ejecución ===
logger = logging.getLogger('ejecucion')
logger.setLevel(logging.INFO)

log_filename = ejecucion_dir / f'ejecucion_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'
file_handler = logging.FileHandler(log_filename, encoding='utf-8')
file_handler.setLevel(logging.INFO)

formatter = logging.Formatter('%(asctime)s | %(levelname)s | %(message)s')
file_handler.setFormatter(formatter)
logger.addHandler(file_handler)

# === Logger para incidencias ===
logger_incidencias = logging.getLogger('incidencias')
logger_incidencias.setLevel(logging.INFO)

incidencias_filename = incidencias_dir / f'incidencias_{datetime.now().strftime("%Y%m%d")}.log'
incidencias_handler = logging.FileHandler(incidencias_filename, encoding='utf-8')
incidencias_handler.setLevel(logging.INFO)
incidencias_handler.setFormatter(formatter)
logger_incidencias.addHandler(incidencias_handler)

# === Logger para notificaciones ===
logger_notificaciones = logging.getLogger('notificaciones')
logger_notificaciones.setLevel(logging.INFO)

notificaciones_filename = notificaciones_dir / f'Error_Autorizaciones_{datetime.now().strftime("%Y%m%d")}.log'
notificaciones_handler = logging.FileHandler(notificaciones_filename, encoding='utf-8')
notificaciones_handler.setLevel(logging.INFO)
notificaciones_handler.setFormatter(formatter)
logger_notificaciones.addHandler(notificaciones_handler)