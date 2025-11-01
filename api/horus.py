import requests
import os
class ApiPortalHorus:
    def __init__(self, base_url: str):#, token: str
        self.base_url = base_url.rstrip("/")
        self.token = None

    def login(self, email: str, password: str):
        url = f"{self.base_url}/auth/validar-usuario"
        payload = {
            "email": email,
            "password": password
        }
        try:
            response = requests.post(url, json=payload)
            response.raise_for_status()
            data = response.json()
            self.token = data.get("access_token") or data.get("token")
            print("✅ Login exitoso. Token obtenido.")
            return data
        except requests.exceptions.HTTPError as e:
            print(f"❌ Error en la autenticación: {e}")
            return None

    def _headers(self):
        if not self.token:
            raise ValueError("No hay token de autenticación. Debe hacer login primero.")
        return {
            "Authorization": f"Bearer {self.token}"
        }

    def tipos(self):
        """
        Obtiene los tipos de ordenamiento desde el endpoint:
        GET /ordenamiento/tipos
        """
        url = f"{self.base_url}/ordenamiento/tipos"
        try:
            response = requests.get(url, headers=self._headers())
            response.raise_for_status()
            data = response.json()
            print("Tipos de ordenamiento obtenidos correctamente.")
            return data
        except requests.exceptions.RequestException as e:
            print(f"Error al obtener tipos de ordenamiento: {e}")
            if 'response' in locals():
                print(f"Respuesta del servidor: {response.text}")
            return None

    def obtener_id_tipo(self, nombre_tipo: str, json_data):
        """
        Busca en la respuesta de /ordenamiento/tipos el ID correspondiente a un tipo específico.
        
        :param nombre_tipo: Nombre del tipo a buscar (ej: "Servicios").
        :param json_data: Lista de diccionarios con los datos de tipos.
        :return: ID del tipo si se encuentra, False si no existe.
        """
        try:
            for item in json_data:
                if item.get("nombre", "").strip().lower() == nombre_tipo.strip().lower():
                    print(f"Tipo '{nombre_tipo}' encontrado con ID: {item.get('id')}")
                    return item.get("id")
            print(f"Tipo '{nombre_tipo}' no encontrado en la lista.")
            return False
        except Exception as e:
            print(f"Error al obtener ID del tipo '{nombre_tipo}': {e}")
            return False

    def historico(self, documento: str, tipo: int, orden_id: str = ""):
        """
        Consulta el historial de ordenamientos.

        Endpoint:
        POST /ordenamiento/historico

        Parámetros:
            documento (str): Número de documento del paciente o profesional.
            tipo (int): Tipo de búsqueda (ejemplo: 1 = paciente, 2 = profesional).
            orden_id (str): (Opcional) ID específico de la orden a consultar.

        Retorna:
            dict | None: Datos del histórico o None si ocurre un error.
        """
        url = f"{self.base_url}/ordenamiento/historico"
        payload = {
            "documento": str(documento),
            "tipo": str(tipo),
            "orden_id": str(orden_id)
        }

        print(f"Payload para histórico: {payload}")
        try:
            response = requests.post(url, headers=self._headers(), json=payload)
            response.raise_for_status()
            data = response.json()
            print("Histórico obtenido correctamente.")
            return data
        except requests.exceptions.RequestException as e:
            print(f"Error al obtener histórico: {e}")
            if 'response' in locals():
                print(f"Respuesta del servidor: {response.text}")
            return None

    def obtener_id_y_validar_cambio(self, data, numero_orden):
        """
        Busca en la lista de registros el que coincida con 'orden_id' y retorna:
        - El 'id' del registro.
        - True si 'cambio_orden' tiene elementos, False si está vacío o no existe.

        :param data: list - Lista de registros JSON (cada registro es un diccionario)
        :param numero_orden: int o str - Número de orden a buscar
        :return: tuple (id, tiene_cambio) o (None, False) si no se encuentra
        """
        try:
            for registro in data:
                if str(registro.get("orden_id")) == str(numero_orden):
                    id_registro = registro.get("id")
                    cambio_orden = registro.get("cambio_orden", [])
                    tiene_cambio = bool(cambio_orden and len(cambio_orden) > 0)
                    
                    return id_registro, tiene_cambio

            # Si no se encuentra la orden
            return None, False

        except Exception as e:
            print(f"Error al obtener id y validar cambio_orden: {e}")
            return None, False

    def buscar_prestador(self, nombre: str):
        url = f"{self.base_url}/reps/listar?page=0"
        payload = {
            "prestador": nombre
        }
        try:
            response = requests.post(url, json=payload, headers=self._headers())
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            print(f"Error al buscar prestador: {e}")
            return False

    def obtener_id_prestador(self, nombre: str, json_data):
        id_prestador = None

        # json_data es una lista, iteramos directamente
        print("Antes del for del error")
        for item in json_data:
            print(f"Despues del for del error tipo de dato: {type(item)}")
            if item.get("nombre", "").strip().lower() == nombre.strip().lower():
                print("Antes del try del error")
                try:
                    print(f"Item encontrado: {item}")   
                    id_prestador = item.get("id")
                except Exception as e:
                    print(f"Error al obtener el ID del prestador: {e}")
                break

        if id_prestador is not None:
            print(f"ID encontrado: {id_prestador}")
            return id_prestador
        else:
            print("No se encontró coincidencia exacta")
            return False

    def actualizar_direccionamiento(self, id_registro: int, id_prestador: int, motivo: str, tipo: int, nombre_archivo: str, adjunto_uuid: str):
        """
        Actualiza un direccionamiento existente en el sistema Horus.
        
        """
        url = f"{self.base_url}/ordenamiento/actualizarRep"

        # Construimos el form-data
        form_data = {
            "id": str(id_registro),
            "rep_id": str(id_prestador),
            "motivo": motivo,
            "tipo": str(tipo),
            "adjuntos[0][nombre]": f"{nombre_archivo}.pdf",
            "adjuntos[0][uuid]": adjunto_uuid
        }

        # Añadimos los adjuntos con su estructura form-data
        #for i, adjunto in enumerate(adjuntos):
        #    form_data[f"adjuntos[{i}][nombre]"] = adjunto["nombre"]
        #    form_data[f"adjuntos[{i}][uuid]"] = adjunto["uuid"]

        try:
            response = requests.post(url, headers=self._headers(), data=form_data)
            response.raise_for_status()
            data = response.json()
            print("Dirección actualizada correctamente.")
            return data
        except requests.exceptions.RequestException as e:
            print(f"Error al actualizar direccionamiento: {e}")
            if 'response' in locals():
                print(f"Respuesta del servidor: {response.text}")
            return None

    def guardar_adjuntos_direccionamiento(self, cambios_orden_id: int, nombre_archivo: str, ruta: str):
        """
        Guarda los adjuntos asociados a un direccionamiento.

        Parámetros:
            cambios_orden_id (int): ID del cambio de orden.
            nombre (str): Nombre del archivo (ej. 'iorden.pdf').
            ruta (str): Ruta del archivo en Azure (ej. '/adjuntosCambioOrdenes/16227578_iorden.pdf').
        """
        url = f"{self.base_url}/ordenamiento/guardar-adjuntos-direccionamiento"

        # Crear el cuerpo JSON esperado por el API
        payload = {
            "adjuntos": [
                    {
                        "cambios_orden_id": cambios_orden_id,
                        "nombre": nombre_archivo,
                        "ruta": ruta
                    }
                ]
            }

        try:
            response = requests.post(url, headers=self._headers(), json=payload)
            response.raise_for_status()

            data = response.json()
            print("Adjuntos de direccionamiento guardados correctamente.")
            return data

        except requests.exceptions.HTTPError as e:
            print(f"Error HTTP al guardar adjuntos: {e}")
            print(f"➡ Código de estado: {response.status_code}")
            print(f"➡ Respuesta del servidor: {response.text}")
        except requests.exceptions.ConnectionError:
            print("Error de conexión: no se pudo conectar con el servidor.")
        except requests.exceptions.Timeout:
            print("Tiempo de espera agotado al intentar guardar adjuntos.")
        except requests.exceptions.RequestException as e:
            print(f"Error desconocido: {e}")
        except Exception as e:
            print(f"Error inesperado: {e}")

        return None
    
    def descargar_pdf_autorizacion(self, tipo: str, id_val: str, detalles: dict, download_dir: str = None, filename: str = None):
        url = f"{self.base_url}/pdf"
        payload = {
            "tipo": tipo,
            "id": id_val,
            "detalles": {
                "id": detalles
            }
        }
        

        # Si no se especifica carpeta, se usa carpeta actual
        if not download_dir:
            download_dir = os.getcwd()
        os.makedirs(download_dir, exist_ok=True)

        if not filename:
            filename = f"{filename}.pdf"
        output_path = os.path.join(download_dir, f"{filename}.pdf")

        try:
            response = requests.post(url, headers=self._headers(), json=payload, stream=True)
            response.raise_for_status()
            with open(output_path, "wb") as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            print(f"PDF guardado en {output_path}")
            return output_path
        except requests.exceptions.HTTPError as e:
            #print(f"Error {response.status_code}: {response.text}")
            return False

    def log_out(self):
        """
        Cierra la sesión del usuario.
        """
        url = f"{self.base_url}/auth/logout"
        try:
            response = requests.post(url, headers=self._headers())
            response.raise_for_status()
            print("Sesión cerrada correctamente.")
            self.token = None  
            return True
        except requests.exceptions.HTTPError as e:
            print(f"Error al cerrar sesión: {e}")
            return False


#api = ApiPortalHorus("https://backend.horus-health.com/api/", "eyJ0eXAiOiJKV1QiLCJhbGciOiJSUzI1NiJ9.eyJhdWQiOiIzNyIsImp0aSI6ImQ4ZWM2YzYzOGE5ZmEwMDk0NjRmZGMyNGI2ODkwMTNkMWMzZDE2ZTk3MTExNDMzODg4N2ZiOGY1ZWI5MjBjZWU0MWNmNWRlNDM0ZmM0ODQwIiwiaWF0IjoxNzU1MDMzNzg4LjEwOTY5OSwibmJmIjoxNzU1MDMzNzg4LjEwOTcwMSwiZXhwIjoxNzg2NTY5Nzg4LjEwNzQ4Mywic3ViIjoiMzU5OTAyOCIsInNjb3BlcyI6W119.dNfpNKq6N1qn1HQShoHTuCgoFforjiPN5VDjxsCwGn0hKoWWxHPhbyU3g6f3GhGkN-ZOTuXJiwkle7_0rD-1YsMq8TVq2ez2t0wjUHclyNPY52GCamUtEmxRVkXL9wczKZCmQRPBBp7aFT8TCZsVeYHpShJLF-r-Zh1pVIr9pBOgCzN5xP3hsYxnEeOT8AbKH2y--h7vgNVXHH4ciyYbAlnjdnIfLGW-mOL7BWJXhNyucWYgY8ug7YeTjsdXdiUPerB9Cml4y5aY6hUV_XRyd8c4B9iqEjfQU5bkmwj-yoi2lLMuXyOBq3eKbQdr45ABG_Jl61aOJDVfpP1UO3z7L73WivwYPrkJyn0OSBpG0APq3A557WtTZdoVtcSTWk_EiG4PfZHBvnr2EeerJTrj5HXXAWKjxSA1zRp3KdfcRP9Njry2LqBTOkGDGhmOhextCQplTdluvGjrgpvxo40ub5rj2a_3ylwurNLWn-pgMzR3qHtKrLCdC4HAIBXqEojCVWRCtYF2-y2BKZIVeoy3Q-Pm8YZuz4oy7Ksni1-2A-KzdzcQF2JZ048AW4QVLc-s9viOaijzWVwga_MKT7ZgjThDEnSO9RFdF198hqBZl1lIHab5beQ9_-qXZ9xllg_XerQZJAoSToJoYRBw42M5Q7uEaYUDfexLH2jan7Zv0g0")
#respuesta = api.guardar_adjunto_transcripcion("8997976", "iorden")
#print(respuesta)