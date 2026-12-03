import streamlit as st
import speech_recognition as sr
import imageio_ffmpeg
import subprocess
import tempfile
import os
import io
from cryptography.fernet import Fernet

st.set_page_config(
    page_title="Audio Converter",
    layout="wide"
)
st.markdown("""
<style>

html, body, .stApp {
    font-family: 'Segoe UI', Arial, sans-serif;
}

h1 {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 38px !important;
    font-weight: 600 !important;
    letter-spacing: -1px;
}

h2 {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 26px !important;
    font-weight: 500 !important;
}

h3 {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 20px !important;
    font-weight: 500 !important;
}

p, label {
    font-family: 'Segoe UI', Arial, sans-serif !important;
    font-size: 16px;
    font-weight: 400;
}

.stButton button, .stDownloadButton button {
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 15px;
    font-weight: 500;
    border-radius: 10px;
    padding: 10px 20px;
}

</style>
""", unsafe_allow_html=True)

valores = {
    "texto": "",
    "encriptado": "",
    "desencriptado": "",
    "binario_completo": None
}

for nombre, valor in valores.items():
    if nombre not in st.session_state:
        st.session_state[nombre] = valor

if "clave" not in st.session_state:
    st.session_state.clave = Fernet.generate_key()

cifrador = Fernet(st.session_state.clave)


def limpiar_resultados():
    st.session_state.texto = ""
    st.session_state.encriptado = ""
    st.session_state.desencriptado = ""
    st.session_state.binario_completo = None


def convertir_binario(datos):
    tabla = [format(i, "08b").encode() for i in range(256)]
    resultado = io.BytesIO()

    for inicio in range(0, len(datos), 65536):
        bloque = datos[inicio:inicio + 65536]
        if inicio > 0:
            resultado.write(b" ")
        resultado.write(b" ".join(tabla[byte] for byte in bloque))

    return resultado.getvalue()


with st.sidebar:

    st.title("Audio Converter")

    st.divider()

    st.subheader("Información del sistema")

    st.write("Lenguaje: Python")
    st.write("Interfaz: Streamlit")
    st.write("Reconocimiento: Google Speech Recognition")
    st.write("Procesamiento: FFmpeg")
    st.write("Encriptación: Fernet")
    st.write("Versión: 1.0")

    st.divider()

    st.subheader("Idiomas disponibles")

    st.write("Español")
    st.write("Inglés")
    st.write("Francés")
    st.write("Italiano")
    st.write("Portugués")
    st.write("Alemán")

    st.divider()

    st.caption("Proyecto académico")
    st.caption("Instituto Tecnológico de Las Américas")


st.title("Audio Converter")

st.subheader("Conversión, representación binaria y encriptación")

st.write(
    "Transforma archivos de audio en texto y protege "
    "la información mediante técnicas de encriptación."
)

st.divider()

st.header("01. Cargar archivo")

izquierda, derecha = st.columns(2)

with izquierda:

    archivo = st.file_uploader(
        "Seleccione un archivo de audio",
        type=[
            "mp3", "wav", "ogg", "m4a",
            "aac", "flac", "wma", "opus",
            "aiff", "amr", "webm", "aif", "m4b"
        ],
        on_change=limpiar_resultados
    )

with derecha:

    idiomas = {
        "Español": "es-DO",
        "Inglés": "en-US",
        "Francés": "fr-FR",
        "Italiano": "it-IT",
        "Portugués": "pt-BR",
        "Alemán": "de-DE"
    }

    idioma = st.selectbox(
        "Seleccione el idioma del audio",
        list(idiomas.keys()),
        on_change=limpiar_resultados
    )

if archivo is not None:

    datos = archivo.getvalue()

    extension = os.path.splitext(archivo.name)[1].upper()

    st.success(f"Archivo cargado: {archivo.name}")

    st.audio(archivo, format=archivo.type)

    st.header("02. Información del archivo")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Formato", extension)
    c2.metric("Tamaño", f"{len(datos) / 1024:.2f} KB")
    c3.metric("Bytes", f"{len(datos):,}")
    c4.metric("Bits", f"{len(datos) * 8:,}")

    st.divider()

    c1, c2 = st.columns(2)

    with c1:
        convertir = st.button(
            "Convertir a texto",
            type="primary",
            use_container_width=True
        )

    with c2:
        st.button(
            "Limpiar resultados",
            on_click=limpiar_resultados,
            use_container_width=True
        )

    if convertir:

        limpiar_resultados()

        with st.spinner("Procesando archivo de audio..."):

            try:

                with tempfile.TemporaryDirectory() as carpeta:

                    entrada = os.path.join(
                        carpeta, "entrada_audio"
                    )

                    salida = os.path.join(
                        carpeta, "audio.wav"
                    )

                    with open(entrada, "wb") as f:
                        f.write(datos)

                    subprocess.run(
                        [
                            imageio_ffmpeg.get_ffmpeg_exe(),
                            "-y",
                            "-i", entrada,
                            "-ac", "1",
                            "-ar", "16000",
                            "-c:a", "pcm_s16le",
                            salida
                        ],
                        capture_output=True,
                        check=True
                    )

                    reconocedor = sr.Recognizer()
                    reconocedor.operation_timeout = 30

                    with sr.AudioFile(salida) as fuente:

                        audio = reconocedor.record(fuente)

                    st.session_state.texto = (
                        reconocedor.recognize_google(
                            audio,
                            language=idiomas[idioma]
                        )
                    )

                    st.success(
                        "Audio convertido correctamente."
                    )

            except sr.UnknownValueError:

                st.error(
                    "No se pudo reconocer la voz del audio."
                )

            except sr.RequestError:

                st.error(
                    "No se pudo conectar al servicio "
                    "de reconocimiento."
                )

            except Exception as error:

                st.error(f"Error al procesar: {error}")

    if st.session_state.texto:

        st.divider()

        st.header("03. Transcripción del audio")

        texto = st.session_state.texto

        st.code(
            texto,
            language=None,
            wrap_lines=True
        )

        c1, c2 = st.columns(2)

        c1.metric(
            "Cantidad de palabras",
            len(texto.split())
        )

        c2.metric(
            "Cantidad de caracteres",
            len(texto)
        )

        st.download_button(
            "Descargar transcripción",
            data=texto,
            file_name="transcripcion.txt",
            mime="text/plain",
            on_click="ignore"
        )

        st.divider()

        st.header("04. Representación binaria")

        binario = " ".join(
            format(byte, "08b")
            for byte in datos[:256]
        )

        st.code(
            binario,
            language=None,
            wrap_lines=True
        )

        st.caption(
            "Vista previa de los primeros 256 bytes "
            "del archivo original."
        )

        if len(datos) <= 5 * 1024 * 1024:

            if st.button("Preparar código binario completo"):

                st.session_state.binario_completo = (
                    convertir_binario(datos)
                )

            if st.session_state.binario_completo is not None:

                st.download_button(
                    "Descargar código binario completo",
                    data=st.session_state.binario_completo,
                    file_name="codigo_binario.txt",
                    mime="text/plain",
                    on_click="ignore"
                )

        else:

            st.info(
                "La descarga binaria completa está disponible "
                "para archivos de hasta 5 MB."
            )

        st.divider()

        st.header("05. Seguridad y encriptación")

        with st.expander("Información del método de encriptación"):

            st.write(
                "Fernet es un método de encriptación simétrica "
                "que utiliza AES de 128 bits y HMAC-SHA256."
            )

            st.write(
                "La misma clave permite encriptar y "
                "desencriptar la información."
            )

        c1, c2 = st.columns(2)

        with c1:

            if st.button(
                "Encriptar texto",
                type="primary",
                use_container_width=True
            ):

                st.session_state.encriptado = (
                    cifrador.encrypt(
                        texto.encode("utf-8")
                    ).decode()
                )

                st.session_state.desencriptado = ""

        with c2:

            if st.button(
                "Desencriptar texto",
                disabled=not st.session_state.encriptado,
                use_container_width=True
            ):

                st.session_state.desencriptado = (
                    cifrador.decrypt(
                        st.session_state.encriptado.encode()
                    ).decode("utf-8")
                )

        if st.session_state.encriptado:

            st.subheader("Texto encriptado")

            st.code(
                st.session_state.encriptado,
                language=None,
                wrap_lines=True
            )

            st.download_button(
                "Descargar texto encriptado",
                data=st.session_state.encriptado,
                file_name="texto_encriptado.txt",
                mime="text/plain",
                on_click="ignore"
            )

            st.download_button(
                "Guardar clave de encriptación",
                data=st.session_state.clave,
                file_name="clave.key",
                mime="application/octet-stream",
                on_click="ignore"
            )

            st.caption(
                "Guarde la clave de forma privada. "
                "No la comparta junto al texto encriptado."
            )

        if st.session_state.desencriptado:

            st.success(
                "Texto desencriptado correctamente."
            )

            st.subheader("Texto recuperado")

            st.code(
                st.session_state.desencriptado,
                language=None,
                wrap_lines=True
            )

            st.download_button(
                "Descargar texto recuperado",
                data=st.session_state.desencriptado,
                file_name="texto_recuperado.txt",
                mime="text/plain",
                on_click="ignore"
            )

else:

    st.info(
        "Seleccione un archivo de audio para comenzar."
    )

st.divider()

st.caption(
    "Audio Converter 1.0 | Proyecto académico | ITLA"
)