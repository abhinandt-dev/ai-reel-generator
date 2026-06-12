import os
from elevenlabs import VoiceSettings
from elevenlabs.client import ElevenLabs
from config import ELEVENLABS_API_KEY

if not ELEVENLABS_API_KEY:
    raise ValueError("ELEVENLABS_API_KEY is not set in config.py")

client = ElevenLabs(api_key=ELEVENLABS_API_KEY)

def text_to_speech_file(text: str, folder: str) -> str:
    if not text or not text.strip():
        raise ValueError("Text cannot be empty")

    try:
        response = client.text_to_speech.convert(
            voice_id="pNInz6obpgDQGcFmaJgB",
            output_format="mp3_22050_32",
            text=text,
            model_id="eleven_turbo_v2_5",
            voice_settings=VoiceSettings(
                stability=0.0,
                similarity_boost=1.0,
                style=0.0,
                use_speaker_boost=True,
                speed=1.0,
            ),
        )
    except Exception as e:
        raise RuntimeError(f"ElevenLabs API error: {e}")

    save_file_path = os.path.join(f"user_uploads/{folder}", "audio.mp3")

    try:
        with open(save_file_path, "wb") as f:
            for chunk in response:
                if chunk:
                    f.write(chunk)
    except Exception as e:
        raise RuntimeError(f"Failed to save audio file: {e}")

    size = os.path.getsize(save_file_path)
    if size == 0:
        raise RuntimeError("Audio file is empty — ElevenLabs returned no data")

    print(f"Audio saved: {save_file_path} ({size} bytes)")
    return save_file_path