import io
import logging
import os
import wave

logger = logging.getLogger(__name__)

_transcriber = None
_transcriber_attempted = False


def _get_transcriber():
    """Lazy-load Whisper-Tiny only when enabled and model files are present."""
    global _transcriber, _transcriber_attempted
    if _transcriber_attempted:
        return _transcriber

    _transcriber_attempted = True
    if os.environ.get("ENABLE_LOCAL_WHISPER", "true").lower() not in ("true", "1", "yes"):
        return None
    if not os.path.isdir("./local_whisper_model"):
        logger.info("local_whisper_model directory not found; voice transcription disabled.")
        return None

    try:
        from transformers import pipeline

        print("Loading Whisper-Tiny model from local folder...")
        _transcriber = pipeline("automatic-speech-recognition", model="./local_whisper_model")
        print("Whisper-Tiny model loaded successfully from local folder!")
    except Exception as e:
        logger.warning(f"Whisper model unavailable: {e}")
        _transcriber = None

    return _transcriber


def process_audio_to_text(audio_bytes):
    """
    Processes WAV audio bytes into text using the Whisper model when available.
    Expects 16kHz mono WAV bytes.
    """
    transcriber = _get_transcriber()
    if transcriber is None:
        return {"error": "Voice transcription model is not enabled on this server."}

    try:
        import numpy as np

        with wave.open(io.BytesIO(audio_bytes), "rb") as wav_file:
            n_channels = wav_file.getnchannels()
            sampwidth = wav_file.getsampwidth()
            framerate = wav_file.getframerate()
            n_frames = wav_file.getnframes()
            audio_data = wav_file.readframes(n_frames)

        if sampwidth == 2:
            audio_np = np.frombuffer(audio_data, dtype=np.int16).astype(np.float32) / 32768.0
        elif sampwidth == 4:
            audio_np = np.frombuffer(audio_data, dtype=np.int32).astype(np.float32) / 2147483648.0
        else:
            return {"error": f"Unsupported sample width: {sampwidth}"}

        if n_channels > 1:
            audio_np = audio_np.reshape(-1, n_channels).mean(axis=1)

        result = transcriber({"sampling_rate": framerate, "raw": audio_np})
        return {"text": result.get("text", "").strip()}

    except Exception as e:
        logger.error(f"Error processing audio: {e}")
        return {"error": str(e)}
