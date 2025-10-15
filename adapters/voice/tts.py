import pyttsx3, logging

log = logging.getLogger("argus.voice.tts")

class VoiceTeller:
    def __init__(self):
        pass  # ya no inicializamos engine aquí

    def say(self, text: str):
        log.info("Hablando: %s", text)
        try:
            engine = pyttsx3.init()
            rate = engine.getProperty("rate")
            engine.setProperty("rate", rate - 20)   # habla un poco más lento
            engine.setProperty("volume", 1.0)       # volumen máximo
            engine.say(text)
            engine.runAndWait()
            engine.stop()
        except Exception as e:
            log.error("Error al hablar: %s", e)
