import json
import os
import queue
import sys
import time

import numpy as np
import sounddevice as sd
from piper import PiperVoice
from vosk import Model, KaldiRecognizer

from cerebro import perguntar_ao_claude
from comandos import encontrar_comando, executar_comando

CAMINHO_MODELO = "modelos/vosk-model-small-pt-0.3"
CAMINHO_VOZ = "vozes/pt_BR-faber-medium.onnx"
TAXA_AMOSTRAGEM = 16000


PALAVRA_ATIVACAO = "oi claudinho"
TEMPO_ESPERA_COMANDO = 8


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


def carregar_reconhecedor():
    """Verifica e carrega o modelo. Devolve o reconhecedor pronto, ou None se der erro."""
    if not verificar_modelo():
        return None

    print("Carregando o modelo de voz...", flush=True)
    try:
        modelo = Model(CAMINHO_MODELO)
    except Exception as erro:
        print(f"ERRO ao carregar o modelo: {erro}", flush=True)
        return None
    print("Modelo carregado!", flush=True)

    return KaldiRecognizer(modelo, TAXA_AMOSTRAGEM)


def carregar_voz():
    """Carrega a voz do Piper. Devolve a voz pronta, ou None se der erro."""
    if not os.path.isfile(CAMINHO_VOZ):
        print(f"ERRO: arquivo de voz não encontrado em {os.path.abspath(CAMINHO_VOZ)}", flush=True)
        return None

    print("Carregando a voz...", flush=True)
    try:
        voz = PiperVoice.load(CAMINHO_VOZ)
    except Exception as erro:
        print(f"ERRO ao carregar a voz: {erro}", flush=True)
        return None
    print("Voz carregada!", flush=True)

    return voz


def falar(voz, texto):
    """Transforma o texto em áudio com o Piper e toca no alto-falante."""
    pedacos = [pedaco.audio_int16_bytes for pedaco in voz.synthesize(texto)]
    audio = np.frombuffer(b"".join(pedacos), dtype=np.int16)

    sd.play(audio, voz.config.sample_rate)
    sd.wait()


def descartar_audio_acumulado(reconhecedor):
    """Joga fora o áudio captado enquanto o Claudinho falava, para ele não ouvir a própria voz."""
    while not fila_audio.empty():
        fila_audio.get_nowait()
    reconhecedor.Reset()


def responder(voz, reconhecedor, texto):
    """Mostra a resposta na tela, fala em voz alta e limpa o áudio acumulado."""
    print(f"Claudinho: {texto}", flush=True)
    falar(voz, texto)
    descartar_audio_acumulado(reconhecedor)


def atender(voz, reconhecedor, texto):
    """Decide se o texto é um comando ou uma pergunta para o Claude, e responde em voz alta."""
    print(f"Você disse: {texto}", flush=True)

    if encontrar_comando(texto) is not None:
        resposta = executar_comando(texto)
    else:
        responder(voz, reconhecedor, "Deixa eu pensar...")
        resposta = perguntar_ao_claude(texto)

    responder(voz, reconhecedor, resposta)


def main():
    reconhecedor = carregar_reconhecedor()
    if reconhecedor is None:
        return

    voz = carregar_voz()
    if voz is None:
        return

    acordado = False
    hora_que_acordou = 0

    with sd.RawInputStream(
        samplerate=TAXA_AMOSTRAGEM,
        blocksize=8000,
        dtype="int16",
        channels=1,
        callback=receber_audio,
    ):
        print(f'Dormindo... diga "{PALAVRA_ATIVACAO}" para me acordar. (Ctrl+C para sair.)', flush=True)

        while True:
            dados = fila_audio.get()

            if acordado and time.time() - hora_que_acordou > TEMPO_ESPERA_COMANDO:
                acordado = False
                print("Ninguém falou nada... voltando a dormir.", flush=True)

            if not reconhecedor.AcceptWaveform(dados):
                continue

            texto = json.loads(reconhecedor.Result()).get("text", "")
            if not texto:
                continue

            if acordado:
                atender(voz, reconhecedor, texto)
                acordado = False
                print("Voltando a dormir...", flush=True)
            elif PALAVRA_ATIVACAO in texto:
                resto = texto.split(PALAVRA_ATIVACAO, 1)[1].strip()
                if resto:
                    atender(voz, reconhecedor, resto)
                    print("Voltando a dormir...", flush=True)
                else:
                    responder(voz, reconhecedor, "Sim?")
                    acordado = True
                    hora_que_acordou = time.time()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nEncerrado.")