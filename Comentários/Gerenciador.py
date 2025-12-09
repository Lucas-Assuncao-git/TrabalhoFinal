import os
import requests
import shutil
from PIL import Image as PILImage

class Download:
    def baixar_imagem(self, url):
        print(f"Iniciando download de: {url}")
        
        try:
            # Faz a requisição simples
            resposta = requests.get(url, stream=True)
            resposta.raise_for_status()

            # Define um nome padrão para facilitar
            nome_arquivo = "imagem_baixada.jpg"

            # Salva o arquivo
            with open(nome_arquivo, 'wb') as arquivo_saida:
                resposta.raw.decode_content = True
                shutil.copyfileobj(resposta.raw, arquivo_saida)
            
            return nome_arquivo

        except Exception as e:
            raise Exception(f"Erro no download: {e}")

class Imagem:
    def __init__(self, caminho):
        self.caminho = caminho
        self.validar()

    def validar(self):
        # Verifica se o arquivo existe
        if not os.path.exists(self.caminho):
            raise FileNotFoundError(f"Arquivo não encontrado: {self.caminho}")
        
        # Verifica se é uma imagem válida abrindo com o Pillow
        try:
            with PILImage.open(self.caminho) as img:
                img.verify() 
        except Exception:
            raise ValueError("O arquivo não é uma imagem válida.")
        
        return True