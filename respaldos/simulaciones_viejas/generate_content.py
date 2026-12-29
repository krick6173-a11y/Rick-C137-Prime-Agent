import os
import openai
import subprocess
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# Configuración - REEMPLAZAR CON TUS CLAVES
OPENAI_API_KEY = "TU_OPENAI_API_KEY"
YOUTUBE_API_KEY = "TU_YOUTUBE_API_KEY"
YOUTUBE_CLIENT_SECRET = "ruta/a/client_secret.json"

openai.api_key = OPENAI_API_KEY

def generar_script(tema, longitud=500):
    prompt = f"Escribe un guion de video de YouTube sobre '{tema}' con aproximadamente {longitud} palabras, estilo atractivo para audiencia del Reino Unido. Incluye indicaciones de imágenes y música de fondo."
    response = openai.Completion.create(
        engine="text-davinci-003",
        prompt=prompt,
        max_tokens=800,
        temperature=0.7,
    )
    return response.choices[0].text.strip()

def texto_a_voz(texto, salida_wav="audio.wav"):
    # Usa la API de TTS de OpenAI (o cualquier TTS) - aquí se usa un placeholder
    # Reemplaza con tu método preferido (e.g., gTTS, ElevenLabs, etc.)
    # Por simplicidad, se asume que tienes un comando `tts-cli` instalado
    subprocess.run(["tts-cli", "-t", texto, "-o", salida_wav])
    return salida_wav

def crear_video(script, audio_wav, salida_mp4="video.mp4"):
    # Divide script en líneas para generar imágenes con DALL·E (placeholder)
    lines = [l.strip() for l in script.split('\n') if l.strip()]
    image_files = []
    for i, line in enumerate(lines[:5]):  # limitamos a 5 imágenes por ejemplo
        img_path = f"img_{i}.png"
        # Placeholder: generar imagen con DALL·E y guardarla
        # Aquí deberías llamar a la API de DALL·E y guardar la imagen
        # subprocess.run(["dalle-cli", "-p", line, "-o", img_path])
        image_files.append(img_path)
    # Crear video con ffmpeg usando imágenes y audio
    # Generamos un video de imágenes estáticas concatenadas
    img_list = "|".join(image_files)
    subprocess.run([
        "ffmpeg", "-y",
        "-loop", "1", "-i", img_list,
        "-i", audio_wav,
        "-c:v", "libx264", "-c:a", "aac",
        "-shortest", salida_mp4
    ])
    return salida_mp4

def subir_youtube(video_path, titulo, descripcion, etiquetas):
    # Autenticación OAuth2
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    import pickle

    scopes = ["https://www.googleapis.com/auth/youtube.upload"]
    creds = None
    token_path = "token.pickle"
    if os.path.exists(token_path):
        with open(token_path, "rb") as token:
            creds = pickle.load(token)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(YOUTUBE_CLIENT_SECRET, scopes)
            creds = flow.run_local_server(port=0)
        with open(token_path, "wb") as token:
            pickle.dump(creds, token)
    youtube = build("youtube", "v3", credentials=creds)
    request_body = {
        "snippet": {
            "categoryId": "22",
            "title": titulo,
            "description": descripcion,
            "tags": etiquetas,
        },
        "status": {"privacyStatus": "public"}
    }
    media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/mp4")
    response = youtube.videos().insert(part="snippet,status", body=request_body, media_body=media).execute()
    print("Video subido, ID:", response["id"])
    return response["id"]

def main():
    tema = "Tecnología emergente en 2025"
    script = generar_script(tema)
    audio = texto_a_voz(script, "audio.wav")
    video = crear_video(script, audio, "final.mp4")
    subir_youtube(video, f"{tema} - Análisis 2025", script[:5000], ["technology", "future", "UK"])

if __name__ == "__main__":
    main()
