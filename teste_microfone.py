import json
import os
import queue
import sys

import sounddevice as sd
from vosk import Model, KaldiRecognizer


CAMINHO_MODELO = "modelos/vosk-model-small-pt-0.3"
TAXA_AMOSTRAGEM = 16000

fila_audio = queue.Queue()


def verificar_modelo():
    """Confere se a pasta do modelo existe e tem os arquivos esperados."""
    caminho_absoluto = os.path.abspath(CAMINHO_MODELO)
    print(f"Procurando o modelo em: {caminho_absoluto}", flush=True)

    if not os.path.isdir(CAMINHO_MODELO):
        print("ERRO: essa pasta não existe.", flush=True)
        return False

    conteudo = os.listdir(CAMINHO_MODELO)
    print(f"Conteúdo da pasta: {conteudo}", flush=True)

    tem_formato_novo = "am" in conteudo and "conf" in conteudo
    tem_formato_antigo = "final.mdl" in conteudo and "mfcc.conf" in conteudo

    if not tem_formato_novo and not tem_formato_antigo:
        print("ERRO: a pasta existe, mas não parece ter um modelo Vosk dentro.", flush=True)
        return False

    return True


def receber_audio(dados, frames, tempo, status):
    """Chamada automaticamente pelo sounddevice a cada pedaço de áudio captado."""
    if status:
        print(status, file=sys.stderr)
    fila_audio.put(bytes(dados))


def main():
    if not verificar_modelo():
        return

    print("Carregando o modelo de voz...", flush=True)

    try:
        modelo = Model(CAMINHO_MODELO)
    except Exception as erro:
        print(f"ERRO ao carregar o modelo: {erro}", flush=True)
        return
    print("Modelo carregado!", flush=True)

    reconhecedor = KaldiRecognizer(modelo, TAXA_AMOSTRAGEM)

    with sd.RawInputStream(
        samplerate=TAXA_AMOSTRAGEM,
        blocksize=8000,
        dtype="int16",
        channels=1,
        callback=receber_audio,
    ):
        print("Pode falar! (Ctrl+C para sair)", flush=True)
        while True:
            dados = fila_audio.get()
            if reconhecedor.AcceptWaveform(dados):
                resultado = json.loads(reconhecedor.Result())
                texto = resultado.get("text", "")
                if texto:
                    print(f"Você disse: {texto}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nEncerrado.")

