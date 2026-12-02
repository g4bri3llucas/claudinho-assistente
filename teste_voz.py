import numpy as np
import sounddevice as sd
from piper import PiperVoice


CAMINHO_VOZ = "vozes/pt_BR-faber-medium.onnx"


def falar(voz, texto):
    """Transforma o texto em áudio com o Piper e toca no alto-falante."""
    pedacos = [pedaco.audio_int16_bytes for pedaco in voz.synthesize(texto)]
    audio = np.frombuffer(b"".join(pedacos), dtype=np.int16)

    sd.play(audio, voz.config.sample_rate)
    sd.wait()


def main():
    print("Carregando a voz...", flush=True)
    voz = PiperVoice.load(CAMINHO_VOZ)
    print("Voz carregada!", flush=True)

    falar(voz, "Oi, Gabriel! Eu sou o Claudinho. Estou pronto para ajudar.")


if __name__ == "__main__":
    main()