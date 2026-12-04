# ============================================================
# AUDIO CONVERTER - PROYECTO ACADÉMICO ITLA
# Conversión de audio a texto, representación binaria,
# encriptación y desencriptación de información.
# ============================================================


# 1. IMPORTACIÓN DE LIBRERÍAS

# Permite crear la interfaz web interactiva.
import streamlit as st

# Permite reconocer la voz y convertirla en texto.
import speech_recognition as sr

# Proporciona acceso al ejecutable de FFmpeg.
import imageio_ffmpeg

# Permite ejecutar programas externos desde Python.
import subprocess

# Permite crear archivos y carpetas temporales.
import tempfile

# Permite manejar rutas y extensiones de archivos.
import os

# Permite trabajar con datos binarios en memoria.
import io

# Permite generar claves, encriptar y desencriptar información.
from cryptography.fernet import Fernet


# 2. CONFIGURACIÓN DE LA PÁGINA

# Establece el título y el diseño de ancho completo.
st.set_page_config(
    page_title="Audio Converter",
    layout="wide"
)


# 3. DISEÑO DE LA INTERFAZ

# Se utiliza CSS para personalizar la apariencia de la aplicación.
# Se modifican las fuentes, tamaños, botones y encabezados.

st.markdown("""
<style>

/* Fuente general de la aplicación */
html, body, .stApp {
    font-family: 'Segoe UI', Arial, sans-serif;
}

/* Diseño del título principal */
h1 {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 38px !important;
    font-weight: 600 !important;
    letter-spacing: -1px;
}

/* Diseño de los encabezados secundarios */
h2 {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 26px !important;
    font-weight: 500 !important;
}

/* Diseño de los subtítulos */
h3 {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 20px !important;
    font-weight: 500 !important;
}

/* Diseño de los párrafos y etiquetas */
p, label {
    font-family: 'Segoe UI', Arial, sans-serif !important;
    font-size: 16px;
    font-weight: 400;
}

/* Personalización de los botones */
.stButton button, .stDownloadButton button {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 15px;
    font-weight: 500;
    border-radius: 10px;
    padding: 10px 20px;
}

</style>
""", unsafe_allow_html=True)


# 4. INICIALIZACIÓN DE VARIABLES

# Diccionario que contiene los valores iniciales del sistema.
valores = {
    "texto": "",
    "encriptado": "",
    "desencriptado": "",
    "binario_completo": None
}

# Recorre el diccionario e inicializa las variables
# que todavía no existen en el estado de la sesión.
# Esto permite conservar los resultados durante la interacción.
for nombre, valor in valores.items():
    if nombre not in st.session_state:
        st.session_state[nombre] = valor

# Comprueba si existe una clave de encriptación.
# Si no existe, genera una nueva mediante Fernet.
if "clave" not in st.session_state:
    st.session_state.clave = Fernet.generate_key()

# Crea el objeto encargado de encriptar y desencriptar.
cifrador = Fernet(st.session_state.clave)


# 5. FUNCIONES AUXILIARES

# Función que elimina los resultados de conversiones anteriores.
# Se utiliza cuando cambia el archivo, el idioma o cuando
# el usuario presiona el botón de limpiar resultados.
def limpiar_resultados():

    # Elimina la transcripción.
    st.session_state.texto = ""

    # Elimina el texto encriptado.
    st.session_state.encriptado = ""

    # Elimina el texto desencriptado.
    st.session_state.desencriptado = ""

    # Elimina la representación binaria almacenada.
    st.session_state.binario_completo = None


# Función encargada de convertir los bytes del archivo
# original en una representación de ceros y unos.
def convertir_binario(datos):

    # Genera las 256 combinaciones posibles de un byte.
    # Cada combinación contiene exactamente 8 bits.
    tabla = [format(i, "08b").encode() for i in range(256)]

    # Crea un espacio en memoria para almacenar el resultado.
    resultado = io.BytesIO()

    # Procesa el archivo en bloques de 65,536 bytes
    # para evitar una operación masiva con todos los datos.
    for inicio in range(0, len(datos), 65536):

        # Obtiene el bloque correspondiente.
        bloque = datos[inicio:inicio + 65536]

        # Agrega un espacio entre los bloques procesados.
        if inicio > 0:
            resultado.write(b" ")

        # Convierte cada byte a binario y une los resultados.
        resultado.write(b" ".join(tabla[byte] for byte in bloque))

    # Retorna la representación binaria completa.
    return resultado.getvalue()


# 6. BARRA LATERAL

# Crea una barra lateral con información del proyecto.
with st.sidebar:

    # Muestra el nombre de la aplicación.
    st.title("Audio Converter")

    # Agrega una línea divisoria.
    st.divider()

    # Presenta las tecnologías utilizadas en el desarrollo.
    st.subheader("Información del sistema")

    st.write("Lenguaje: Python")
    st.write("Interfaz: Streamlit")
    st.write("Reconocimiento: Google Speech Recognition")
    st.write("Procesamiento: FFmpeg")
    st.write("Encriptación: Fernet")
    st.write("Versión: 1.0")

    st.divider()

    # Muestra los idiomas disponibles para la transcripción.
    st.subheader("Idiomas disponibles")

    st.write("Español")
    st.write("Inglés")
    st.write("Francés")
    st.write("Italiano")
    st.write("Portugués")
    st.write("Alemán")

    st.divider()

    # Presenta la información académica del proyecto.
    st.caption("Proyecto académico")
    st.caption("Instituto Tecnológico de Las Américas")


# 7. PANTALLA PRINCIPAL

# Muestra el título principal de la aplicación.
st.title("Audio Converter")

# Presenta las funcionalidades principales del sistema.
st.subheader("Conversión, representación binaria y encriptación")

# Describe brevemente el propósito de la aplicación.
st.write(
    "Transforma archivos de audio en texto y protege "
    "la información mediante técnicas de encriptación."
)

st.divider()


# 8. CARGA DEL ARCHIVO DE AUDIO

# Encabezado de la sección de carga.
st.header("01. Cargar archivo")

# Divide el formulario en dos columnas.
izquierda, derecha = st.columns(2)

# Columna izquierda: selección del archivo.
with izquierda:

    # Permite seleccionar un archivo de audio.
    # La lista type establece las extensiones permitidas.
    # Al cambiar el archivo se eliminan los resultados anteriores.
    archivo = st.file_uploader(
        "Seleccione un archivo de audio",
        type=[
            "mp3", "wav", "ogg", "m4a",
            "aac", "flac", "wma", "opus",
            "aiff", "amr", "webm", "aif", "m4b"
        ],
        on_change=limpiar_resultados
    )


# 9. SELECCIÓN DEL IDIOMA

# Columna derecha: selección del idioma del audio.
with derecha:

    # Diccionario que relaciona cada idioma con su código
    # utilizado por el servicio de reconocimiento de voz.
    idiomas = {
        "Español": "es-DO",
        "Inglés": "en-US",
        "Francés": "fr-FR",
        "Italiano": "it-IT",
        "Portugués": "pt-BR",
        "Alemán": "de-DE"
    }

    # Crea una lista desplegable con los idiomas disponibles.
    # Si cambia el idioma, se limpian los resultados anteriores.
    idioma = st.selectbox(
        "Seleccione el idioma del audio",
        list(idiomas.keys()),
        on_change=limpiar_resultados
    )


# 10. VALIDACIÓN E INFORMACIÓN DEL ARCHIVO

# Comprueba que el usuario haya cargado un archivo.
if archivo is not None:

    # Obtiene todos los datos del archivo en bytes.
    datos = archivo.getvalue()

    # Extrae la extensión del archivo y la convierte a mayúsculas.
    extension = os.path.splitext(archivo.name)[1].upper()

    # Confirma que el archivo se ha cargado correctamente.
    st.success(f"Archivo cargado: {archivo.name}")

    # Permite reproducir el audio directamente en la aplicación.
    st.audio(archivo, format=archivo.type)

    # Presenta la información del archivo.
    st.header("02. Información del archivo")

    # Crea cuatro columnas para mostrar las características.
    c1, c2, c3, c4 = st.columns(4)

    # Muestra el formato del archivo.
    c1.metric("Formato", extension)

    # Calcula el tamaño del archivo en kilobytes.
    c2.metric("Tamaño", f"{len(datos) / 1024:.2f} KB")

    # Muestra la cantidad total de bytes.
    c3.metric("Bytes", f"{len(datos):,}")

    # Calcula los bits multiplicando los bytes por ocho.
    c4.metric("Bits", f"{len(datos) * 8:,}")

    st.divider()


    # 11. BOTONES DE CONTROL

    # Divide los botones en dos columnas.
    c1, c2 = st.columns(2)

    with c1:

        # Botón que inicia la conversión de audio a texto.
        convertir = st.button(
            "Convertir a texto",
            type="primary",
            use_container_width=True
        )

    with c2:

        # Botón que ejecuta la función de limpieza.
        st.button(
            "Limpiar resultados",
            on_click=limpiar_resultados,
            use_container_width=True
        )


    # 12. CONVERSIÓN DE AUDIO A TEXTO

    # Ejecuta el proceso cuando se presiona el botón convertir.
    if convertir:

        # Limpia los resultados de conversiones anteriores.
        limpiar_resultados()

        # Muestra un mensaje mientras se procesa el audio.
        with st.spinner("Procesando archivo de audio..."):

            # Utiliza try para controlar posibles errores.
            try:

                # Crea una carpeta temporal que se elimina
                # automáticamente al finalizar el procesamiento.
                with tempfile.TemporaryDirectory() as carpeta:

                    # Establece la ruta del archivo original.
                    entrada = os.path.join(
                        carpeta, "entrada_audio"
                    )

                    # Establece la ruta del archivo convertido a WAV.
                    salida = os.path.join(
                        carpeta, "audio.wav"
                    )

                    # Abre el archivo en modo escritura binaria
                    # y guarda los datos del audio cargado.
                    with open(entrada, "wb") as f:
                        f.write(datos)


                    # 13. PROCESAMIENTO MEDIANTE FFMPEG

                    # FFmpeg convierte el archivo original a WAV,
                    # un formato compatible con el reconocedor.
                    subprocess.run(
                        [
                            # Obtiene la ubicación de FFmpeg.
                            imageio_ffmpeg.get_ffmpeg_exe(),

                            # Permite sobrescribir archivos existentes.
                            "-y",

                            # Indica el archivo de entrada.
                            "-i", entrada,

                            # Convierte el audio a un canal mono.
                            "-ac", "1",

                            # Establece la frecuencia en 16,000 Hz.
                            "-ar", "16000",

                            # Utiliza una codificación PCM de 16 bits.
                            "-c:a", "pcm_s16le",

                            # Indica el archivo de salida.
                            salida
                        ],

                        # Captura la salida del proceso.
                        capture_output=True,

                        # Genera una excepción si ocurre un error.
                        check=True
                    )


                    # 14. RECONOCIMIENTO DE VOZ

                    # Crea una instancia del reconocedor de voz.
                    reconocedor = sr.Recognizer()

                    # Establece un tiempo de espera de 30 segundos.
                    reconocedor.operation_timeout = 30

                    # Abre el archivo WAV como fuente de audio.
                    with sr.AudioFile(salida) as fuente:

                        # Lee el contenido completo del audio.
                        audio = reconocedor.record(fuente)

                    # Envía el audio al servicio de Google
                    # para convertir la voz en texto.
                    # Utiliza el idioma seleccionado por el usuario.
                    # Este servicio requiere conexión a Internet.
                    st.session_state.texto = (
                        reconocedor.recognize_google(
                            audio,
                            language=idiomas[idioma]
                        )
                    )

                    # Confirma que la conversión fue exitosa.
                    st.success(
                        "Audio convertido correctamente."
                    )


            # 15. MANEJO DE ERRORES

            # Controla los casos en los que no se reconoce la voz.
            except sr.UnknownValueError:

                st.error(
                    "No se pudo reconocer la voz del audio."
                )

            # Controla problemas de conexión con el servicio.
            except sr.RequestError:

                st.error(
                    "No se pudo conectar al servicio "
                    "de reconocimiento."
                )

            # Captura cualquier otro error durante el procesamiento.
            except Exception as error:

                st.error(f"Error al procesar: {error}")


    # 16. PRESENTACIÓN DE LA TRANSCRIPCIÓN

    # Comprueba que exista una transcripción disponible.
    if st.session_state.texto:

        st.divider()

        # Encabezado de la sección de transcripción.
        st.header("03. Transcripción del audio")

        # Recupera el texto almacenado en la sesión.
        texto = st.session_state.texto

        # Muestra el texto convertido en pantalla.
        st.code(
            texto,
            language=None,
            wrap_lines=True
        )

        # Divide las estadísticas en dos columnas.
        c1, c2 = st.columns(2)

        # Calcula la cantidad de palabras de la transcripción.
        c1.metric(
            "Cantidad de palabras",
            len(texto.split())
        )

        # Calcula la cantidad de caracteres del texto.
        c2.metric(
            "Cantidad de caracteres",
            len(texto)
        )

        # Permite descargar la transcripción en formato TXT.
        # La opción ignore evita volver a ejecutar la aplicación
        # cuando se realiza la descarga.
        st.download_button(
            "Descargar transcripción",
            data=texto,
            file_name="transcripcion.txt",
            mime="text/plain",
            on_click="ignore"
        )

        st.divider()


        # 17. REPRESENTACIÓN BINARIA

        # Presenta la sección de representación binaria.
        st.header("04. Representación binaria")

        # Convierte los primeros 256 bytes del archivo original
        # en cadenas binarias de 8 bits.
        binario = " ".join(
            format(byte, "08b")
            for byte in datos[:256]
        )

        # Muestra la representación binaria en pantalla.
        st.code(
            binario,
            language=None,
            wrap_lines=True
        )

        # Informa que únicamente se muestran los primeros bytes.
        st.caption(
            "Vista previa de los primeros 256 bytes "
            "del archivo original."
        )

        # Limita la conversión binaria completa a archivos
        # de hasta 5 MB para reducir el consumo de memoria.
        if len(datos) <= 5 * 1024 * 1024:

            # Botón que prepara la representación binaria completa.
            if st.button("Preparar código binario completo"):

                # Ejecuta la función de conversión binaria
                # y almacena el resultado en la sesión.
                st.session_state.binario_completo = (
                    convertir_binario(datos)
                )

            # Comprueba que el código binario esté disponible.
            if st.session_state.binario_completo is not None:

                # Permite descargar el código binario completo.
                st.download_button(
                    "Descargar código binario completo",
                    data=st.session_state.binario_completo,
                    file_name="codigo_binario.txt",
                    mime="text/plain",
                    on_click="ignore"
                )

        # Si el archivo supera el límite, muestra una advertencia.
        else:

            st.info(
                "La descarga binaria completa está disponible "
                "para archivos de hasta 5 MB."
            )

        st.divider()


        # 18. SEGURIDAD Y ENCRIPTACIÓN

        # Presenta la sección de protección de la información.
        st.header("05. Seguridad y encriptación")

        # Crea un panel desplegable con información sobre Fernet.
        with st.expander("Información del método de encriptación"):

            # Explica los mecanismos utilizados por Fernet.
            st.write(
                "Fernet es un método de encriptación simétrica "
                "que utiliza AES de 128 bits y HMAC-SHA256."
            )

            # Explica que se utiliza la misma clave
            # para encriptar y desencriptar.
            st.write(
                "La misma clave permite encriptar y "
                "desencriptar la información."
            )

        # Divide los botones de seguridad en dos columnas.
        c1, c2 = st.columns(2)


        # 19. ENCRIPTACIÓN DEL TEXTO

        with c1:

            # Botón que inicia la encriptación.
            if st.button(
                "Encriptar texto",
                type="primary",
                use_container_width=True
            ):

                # Convierte el texto a bytes mediante UTF-8.
                # Aplica el método de encriptación de Fernet.
                # Convierte el resultado cifrado a texto
                # y lo almacena en el estado de la sesión.
                st.session_state.encriptado = (
                    cifrador.encrypt(
                        texto.encode("utf-8")
                    ).decode()
                )

                # Elimina resultados anteriores de desencriptación.
                st.session_state.desencriptado = ""


        # 20. DESENCRIPTACIÓN DEL TEXTO

        with c2:

            # Crea el botón para recuperar el texto original.
            # Permanece deshabilitado si no existe texto encriptado.
            if st.button(
                "Desencriptar texto",
                disabled=not st.session_state.encriptado,
                use_container_width=True
            ):

                # Convierte el texto encriptado a bytes.
                # Utiliza la misma clave para desencriptarlo.
                # Decodifica el resultado mediante UTF-8
                # para recuperar el texto original.
                st.session_state.desencriptado = (
                    cifrador.decrypt(
                        st.session_state.encriptado.encode()
                    ).decode("utf-8")
                )


        # 21. PRESENTACIÓN DEL TEXTO ENCRIPTADO

        # Comprueba que exista un texto encriptado.
        if st.session_state.encriptado:

            # Muestra el encabezado correspondiente.
            st.subheader("Texto encriptado")

            # Presenta el resultado de la encriptación.
            st.code(
                st.session_state.encriptado,
                language=None,
                wrap_lines=True
            )

            # Permite descargar el texto encriptado.
            st.download_button(
                "Descargar texto encriptado",
                data=st.session_state.encriptado,
                file_name="texto_encriptado.txt",
                mime="text/plain",
                on_click="ignore"
            )


            # 22. DESCARGA DE LA CLAVE DE ENCRIPTACIÓN

            # Permite guardar la clave utilizada por Fernet.
            # Esta clave es necesaria para recuperar el texto cifrado.
            st.download_button(
                "Guardar clave de encriptación",
                data=st.session_state.clave,
                file_name="clave.key",
                mime="application/octet-stream",
                on_click="ignore"
            )

            # Advierte al usuario que la clave debe mantenerse privada.
            st.caption(
                "Guarde la clave de forma privada. "
                "No la comparta junto al texto encriptado."
            )


        # 23. PRESENTACIÓN DEL TEXTO DESENCRIPTADO

        # Comprueba que exista un texto recuperado.
        if st.session_state.desencriptado:

            # Confirma que la desencriptación fue exitosa.
            st.success(
                "Texto desencriptado correctamente."
            )

            # Muestra el encabezado del texto recuperado.
            st.subheader("Texto recuperado")

            # Presenta el contenido original desencriptado.
            st.code(
                st.session_state.desencriptado,
                language=None,
                wrap_lines=True
            )

            # Permite descargar el texto recuperado en formato TXT.
            st.download_button(
                "Descargar texto recuperado",
                data=st.session_state.desencriptado,
                file_name="texto_recuperado.txt",
                mime="text/plain",
                on_click="ignore"
            )


# 24. ESTADO INICIAL SIN ARCHIVO

# Si el usuario no ha cargado un archivo,
# se muestra un mensaje con las instrucciones iniciales.
else:

    st.info(
        "Seleccione un archivo de audio para comenzar."
    )


# 25. PIE DE PÁGINA

# Agrega una línea divisoria al final de la aplicación.
st.divider()

# Muestra el nombre, versión e identificación del proyecto.
st.caption(
    "Audio Converter 1.0 | Proyecto académico | ITLA"
)


# ============================================================
# FIN DEL CÓDIGO FUENTE
# ============================================================
