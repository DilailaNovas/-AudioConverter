# Audio Converter 1.0

## Descripción del proyecto

Audio Converter es una aplicación web desarrollada en Python
que permite convertir archivos de audio a texto, visualizar
su representación binaria y proteger la información mediante
encriptación.

## Funcionalidades

- Carga de archivos de audio en diferentes formatos.
- Reproducción de audio.
- Conversión de audio a texto.
- Reconocimiento de seis idiomas.
- Visualización de código binario.
- Estadísticas de palabras, caracteres, bytes y bits.
- Encriptación y desencriptación de texto.
- Descarga de la transcripción.
- Descarga del código binario completo.
- Descarga del texto encriptado y recuperado.
- Descarga de la clave de encriptación.
- Limpieza de resultados.

## Tecnologías utilizadas

- Python 3.14.3
- Streamlit
- SpeechRecognition
- FFmpeg
- Imageio-FFmpeg
- Cryptography
- Fernet
- Visual Studio Code

## Requisitos del sistema

- Python instalado.
- Conexión a internet.
- Navegador web.
- Sistema operativo Windows, macOS o Linux.

## Instalación

Crear un entorno virtual:

```bash
python -m venv entorno
```

Activar el entorno virtual en Windows:

```powershell
.\entorno\Scripts\Activate.ps1
```

Instalar las dependencias:

```bash
python -m pip install -r requirements.txt
```

## Ejecución

Ejecutar el siguiente comando:

```bash
python -m streamlit run app.py
```

Abrir la aplicación en el navegador:

http://localhost:8501

## Formatos de audio admitidos

MP3, WAV, OGG, M4A, AAC, FLAC, WMA, OPUS, AIFF,
AMR, WEBM, AIF y M4B.

## Seguridad

El sistema utiliza Fernet como método de encriptación
simétrica para proteger el texto obtenido del audio.

La clave debe mantenerse privada.

## Limitaciones

- La transcripción requiere conexión a internet.
- El audio se envía al servicio de reconocimiento de Google.
- La descarga binaria completa admite archivos de hasta 5 MB.
- La clave de encriptación se genera por sesión.
- El sistema está diseñado principalmente para audios cortos.
- El programa ha sido probado en Windows.

## Información académica

Instituto Tecnológico de Las Américas (ITLA).

Proyecto académico desarrollado con fines educativos.

Versión: 1.0