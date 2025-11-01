import os
from azure.storage.fileshare import ShareFileClient
from azure.core.exceptions import ResourceNotFoundError

def subir_archivo_azure(connection_string: str, share_name: str, path_remoto: str, ruta_local: str):
    """
    Sube un archivo desde el sistema local a Azure File Storage.

    :param connection_string: Cadena de conexión a Azure Storage
    :param share_name: Nombre del file share
    :param path_remoto: Ruta remota donde se guardará el archivo (por ejemplo: '1049613108/4686843/ejemplo.pdf')
    :param ruta_local: Ruta local del archivo que deseas subir
    :return: True si fue exitoso, False si falló
    """
    try:
        file_client = ShareFileClient.from_connection_string(
            conn_str=connection_string,
            share_name=share_name,
            file_path=path_remoto
        )

        # Leer archivo local
        with open(ruta_local, "rb") as f:
            file_data = f.read()

        file_size = len(file_data)

        # Crear archivo en Azure con el tamaño
        file_client.create_file(file_size)

        # Subir contenido en bloques (opcional: podrías dividirlo si es muy grande)
        file_client.upload_range(data=file_data, offset=0, length=file_size)

        print(f"Archivo '{ruta_local}' subido correctamente como '{path_remoto}' en Azure.")
        return True

    except Exception as e:
        print(f"Error al subir archivo a Azure: {e}")
        return False
    
def descargar_archivo_azure(connection_string: str, share_name: str, path_remoto: str, ruta_destino_local: str):
    """
    Descarga un archivo desde Azure File Storage usando cadena de conexión.

    :param connection_string: Cadena de conexión a Azure Storage
    :param share_name: Nombre del file share
    :param path_remoto: Ruta dentro del share del archivo a descargar
    :param ruta_destino_local: Ruta local donde guardar el archivo descargado
    :return: True si fue exitoso, False si falló
    """
    try:
        file_client = ShareFileClient.from_connection_string(
            conn_str=connection_string,
            share_name=share_name,
            file_path=path_remoto
        )
        
        os.makedirs(os.path.dirname(ruta_destino_local), exist_ok=True)

        with open(ruta_destino_local, "wb") as f:
            stream = file_client.download_file()
            f.write(stream.readall())

        print(f"Archivo descargado correctamente en: {ruta_destino_local}")
        return True
    except Exception as e:
        print(f"Error al descargar archivo desde Azure: {e}")
        return False

def eliminar_archivo_azure(connection_string: str, share_name: str, path_remoto: str):
    """
    Elimina un archivo de Azure File Share.

    :param connection_string: Cadena de conexión a Azure Storage.
    :param share_name: Nombre del file share.
    :param path_remoto: Ruta del archivo dentro del share (por ejemplo: '1049613108/4686843/ejemplo.pdf').
    :return: True si el archivo fue eliminado correctamente, False si no existe o hubo error.
    """
    try:
        # Crear cliente del archivo
        file_client = ShareFileClient.from_connection_string(
            conn_str=connection_string,
            share_name=share_name,
            file_path=path_remoto
        )

        # Intentar eliminar el archivo
        file_client.delete_file()
        print(f"Archivo eliminado correctamente de Azure: {path_remoto}")
        return True

    except ResourceNotFoundError:
        print(f"El archivo no existe en Azure: {path_remoto}")
        return False

    except Exception as e:
        print(f"Error al eliminar archivo desde Azure: {e}")
        return False
