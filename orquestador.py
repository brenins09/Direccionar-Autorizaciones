import openpyxl
from api.horus import ApiPortalHorus
from dotenv import load_dotenv
from logs.log_config import logger, logger_incidencias, logger_notificaciones
import os
from azure.descargar_orden import descargar_archivo_azure, eliminar_archivo_azure, subir_archivo_azure
import posixpath
import uuid
import shutil

#Variables de entrada
ruta_excel = r'files\OCGN-GestionadoDesde20251020_FULL-CRUCE.xlsx'

# Cargar las variables desde el archivo .env
load_dotenv()
url_base_horus                  = os.getenv("URL_HORUS")
usuario_horus                   = os.getenv("USUARIO_HORUS")
contrasenia_horus               = os.getenv("CONTRASENIA_HORUS")   

# Variables para Azure
cadena_conexion                 = os.getenv("CADENA_CONEXION_AZURE")
share_name                      = os.getenv("SHARE_NAME")

#Instanciar la api de horus
api_horus               = ApiPortalHorus(url_base_horus)
token_horus             = api_horus.login(usuario_horus, contrasenia_horus)
logger.info(f"Token horus: {token_horus}")
print(f"Token horus: {token_horus}")

try:
        
    #Obtener el id del servicio
    respuesta_consultar_tipos = api_horus.tipos()
    print(f"Tipos de servicio: {respuesta_consultar_tipos}")
    id_servicio = api_horus.obtener_id_tipo("Servicios", respuesta_consultar_tipos)
    print(f"ID del servicio: {id_servicio}")


    # Abrir el archivo Excel
    wb = openpyxl.load_workbook(ruta_excel)
    hoja = wb.active  # usa la primera hoja

    contador = 0

    # Recorremos las filas, saltando el encabezado (fila 1)
    for i, fila in enumerate(hoja.iter_rows(values_only=True), start=1):
        if i == 1:
            continue  # saltar encabezado

        # Accedemos a las columnas por su índice (0, 1, 2...)
        nombre_sede            = fila[5]
        numero_cita            = fila[6]
        numero_identificacion  = fila[12]
        numero_autorizacion    = fila[18]
        estado                 = fila[28]
        

        if estado == "GESTIONADA" or fila[29] == "DIRECCIONADA":
            print(f"La autorización {numero_autorizacion} ya está direccionada. Se omite.")
            continue

        print(f"Fila {i}:")
        print(f"  Sede: {nombre_sede}")
        print(f"  Número de cita: {numero_cita}")
        print(f"  Identificación: {numero_identificacion}")
        print(f"  Autorización: {numero_autorizacion}")
        print(f"  Estado: {estado}")
        print("-" * 50)

        # listar el historico del paciente y obtener el id del registro que quiero direccionar mediante el numero de autorizacion
        respuesta_historico_paciente = api_horus.historico(numero_identificacion, id_servicio)
        id_registro, se_encuentra_direccionada = api_horus.obtener_id_y_validar_cambio(respuesta_historico_paciente, numero_autorizacion)
        print(id_registro, se_encuentra_direccionada)

        if se_encuentra_direccionada == True:
            print(f"La autorización {numero_autorizacion} ya tiene un cambio de orden registrado. Se omite.")
            # Después de descargar y procesar todo para la fila actual:
            hoja.cell(row=i, column=30, value="DIRECCIONADA")
            continue

        #Buscar el prestador por nombre
        respuesta_buscar_prestador = api_horus.buscar_prestador(nombre_sede)
        print(f"Respuesta buscar prestador: {respuesta_buscar_prestador}")
        id_prestador = api_horus.obtener_id_prestador(nombre_sede, respuesta_buscar_prestador)
        print(f"ID del prestador: {id_prestador}")

        
        # Asegurarse que sean strings para evitar errores en la construcción de rutas
        numero_identificacion = str(numero_identificacion)
        numero_cita = str(numero_cita)

        # Descargar el archivo de la orden desde Azure
        path_orden = posixpath.join(numero_identificacion, numero_cita, "iorden.pdf")
        archivo_local_orden = os.path.join(".", "temp", numero_identificacion, numero_cita, "iorden.pdf")
        descargo_archivo_azure = descargar_archivo_azure(cadena_conexion, share_name, path_orden, archivo_local_orden)

        # Actualizar el direccionamiento de la autorizacion en horus
        uuid_guardar_archivo  = str(uuid.uuid4())
        nombre_archivo = "iorden"
        respuesta_direccionar = api_horus.actualizar_direccionamiento(
            id_registro=id_registro,
            id_prestador=id_prestador,
            motivo="Cambio de prestador",
            tipo=id_servicio,
            nombre_archivo=nombre_archivo,
            adjunto_uuid=uuid_guardar_archivo
        )

        print(f"Respuesta direccionar: {respuesta_direccionar}")
        ruta = f"/adjuntosCambioOrdenes/{numero_identificacion}_{nombre_archivo}"

        #url_put = respuesta_direccionar["urls"][0]["url"]["url"]
        id_orden = respuesta_direccionar["cambioOrdenId"]
        print(f"URL para subir el archivo: {ruta} y el id de la orden: {id_orden}")

        respuesta_guardar_archivo = api_horus.guardar_adjuntos_direccionamiento(
            cambios_orden_id=id_orden,
            nombre_archivo=nombre_archivo,
            ruta=ruta,)
        print(f"Respuesta guardar archivo: {respuesta_guardar_archivo}")

        # Eliminar la autorizacion sin direccionar del local storage
        path_autorizacion = posixpath.join(numero_identificacion, numero_cita, "auto.pdf")
        respuesta_eliminar_auth_azure = eliminar_archivo_azure(
            connection_string=cadena_conexion,
            share_name=share_name,
            path_remoto=path_autorizacion,
        )
        print(f"Respuesta eliminar autorizacion azure: {respuesta_eliminar_auth_azure}")

        # Descargar el pdf de la autorizacion de Horus
        tipo = "servicio"
        archivo_local_auto = os.path.join(".", "temp", numero_identificacion, numero_cita)
        file_autorizacion = "auto"
        print(f"Datos descarga aut: {tipo}, {numero_autorizacion}, {id_registro}, {archivo_local_auto}, {file_autorizacion}")
        respuesta_descargar_pdf = api_horus.descargar_pdf_autorizacion(
            tipo, 
            numero_autorizacion, 
            id_registro, 
            archivo_local_auto, 
            file_autorizacion)
        print(f"Respuesta descarga pdf: {respuesta_descargar_pdf}")

        #Subir el pdf de la autorizacion al local storage de Azure
        ruta_local_auto = posixpath.join(".", "temp", numero_identificacion, numero_cita, "auto.pdf")
        print(ruta_local_auto)
        print(f"1Ruta local auto: {ruta_local_auto}")
        respuesta_subir_auth_azure = subir_archivo_azure(
            connection_string=cadena_conexion,
            share_name=share_name,
            path_remoto=path_autorizacion,
            ruta_local=ruta_local_auto
        )
        print(f"Respuesta subir autorizacion azure: {respuesta_subir_auth_azure}")
        

        #Eliminar la carpeta temporal de la orden
        carpeta_temporal_paciente = os.path.join(".", "temp", numero_identificacion)
        shutil.rmtree(carpeta_temporal_paciente)

        # Después de descargar y procesar todo para la fila actual:
        hoja.cell(row=i, column=29, value="GESTIONADA")
        wb.save(ruta_excel)


        #contador += 1
        #if contador >= 2:
        #    break

        

except Exception as e:
    print(f"Error: {e}")

wb.close()
api_horus.log_out()