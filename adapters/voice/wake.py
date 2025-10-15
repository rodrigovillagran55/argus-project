"""
Wake word + comandos básicos con Vosk (offline).
Escucha el micrófono, detecta la palabra "argus" (o variantes) y ejecuta comandos.
"""

import vosk, sounddevice as sd, queue, json, threading, logging
import re

log = logging.getLogger("argus.voice.wake")

class VoiceAssistant:
    def __init__(self, teller, wake_words=None):
        self.q = queue.Queue()
        # 🚨 Ruta del modelo local
        self.model = vosk.Model("C:/ARGUS/models/vosk-model-small-es-0.42")
        self.rec = vosk.KaldiRecognizer(self.model, 16000)
        self.teller = teller
        # Lista de wake words aceptadas
        self.wake_words = [w.lower() for w in (wake_words or ["argus", "argos", "arhus"])]
        self.active = False

    def _callback(self, indata, frames, time, status):
        """Recibe audio en vivo desde sounddevice"""
        if status:
            log.warning("Input status: %s", status)
        self.q.put(bytes(indata))

    def start(self):
        """Arranca hilo en background que escucha permanentemente"""
        threading.Thread(target=self._listen, daemon=True).start()

    def _listen(self):
        with sd.RawInputStream(
            samplerate=16000, blocksize=8000, dtype="int16",
            channels=1, callback=self._callback
        ):
            log.info("VoiceAssistant activo (wake words: %s)", ", ".join(self.wake_words))
            while True:
                data = self.q.get()
                if self.rec.AcceptWaveform(data):
                    res = json.loads(self.rec.Result())
                    text = res.get("text", "").lower()

                    # --- Debug ---
                    if text:
                        print(">> Escuchado:", text)

                    # Caso 1: wake word + comando en la misma frase
                    if any(w in text for w in self.wake_words) and len(text.split()) > 1:
                        if self.teller:
                            self.teller.say("Comando recibido")
                        log.info("Wake word + comando: %s", text)
                        self._handle(text)

                    # Caso 2: wake word sola (activar escucha)
                    elif not self.active and any(w in text for w in self.wake_words):
                        self.active = True
                        if self.teller:
                            self.teller.say("Te escucho")
                        log.info("Wake word detectada: %s", text)

                    # Caso 3: ya está activo → trata la frase como comando
                    elif self.active:
                        self._handle(text)
                        self.active = False

    def _handle(self, text: str):
        """Responde comandos básicos"""
        log.info("Comando detectado: %s", text)

        # --- Comando: resumen ---
        if "resumen" in text:
            if self.teller:
                self.teller.say("Dispositivos totales: cero. Autorizados: cero. No autorizados: cero.")

        # --- Comando: bloquear ip ---
        elif "bloquea" in text and "ip" in text:
            ip = self._extraer_ip(text)
            if ip:
                if self.teller:
                    self.teller.say(f"Voy a bloquear la dirección {ip}.")
                log.info("Bloqueo de IP solicitado: %s", ip)
            else:
                if self.teller:
                    self.teller.say("No entendí la dirección IP.")

        # --- Comando: whitelist ---
        elif "whitelist" in text or "autoriza" in text:
            ip = self._extraer_ip(text)
            if ip:
                if self.teller:
                    self.teller.say(f"Voy a autorizar la dirección {ip}.")
                log.info("Whitelist solicitado: %s", ip)
            else:
                if self.teller:
                    self.teller.say("No entendí la dirección IP para la whitelist.")

        # --- Ningún comando reconocido ---
        else:
            if self.teller:
                self.teller.say("No entendí el comando.")

    def _extraer_ip(self, text: str) -> str | None:
        """
        Intenta extraer una IP de un texto reconocido.
        Por ahora, busca patrones tipo 192.168.1.100
        """
        patron_ip = r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
        m = re.search(patron_ip, text)
        if m:
            return m.group(0)
        return None
