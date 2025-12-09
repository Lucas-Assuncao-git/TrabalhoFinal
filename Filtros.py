import os
import cv2
import numpy as np
from PIL import Image, ImageFilter, ImageOps
from abc import ABC, abstractmethod

class Filtro(ABC):
    """
    Classe base atualizada para permitir Preview.
    """
    @abstractmethod
    def processar(self, caminho_imagem):
        """Apenas processa e RETORNA o objeto Image (Pillow), sem salvar."""
        pass

    def aplicar(self, caminho_imagem):
        """
        Método para o Terminal: Processa E Salva automaticamente.
        Mantém a compatibilidade com o main_terminal.py.
        """
        # 1. Processa (Pega a imagem na memória)
        img_processada = self.processar(caminho_imagem)
        
        # 2. Gera nome (baseado no nome da classe do filtro)
        sufixo = self.__class__.__name__.replace("Filtro", "").lower()
        nome_saida = self._gerar_nome_saida(caminho_imagem, sufixo)
        
        # 3. Salva
        img_processada.save(nome_saida)
        return nome_saida

    def _gerar_nome_saida(self, caminho_original, sufixo):
        nome, ext = os.path.splitext(caminho_original)
        return f"{nome}_{sufixo}{ext}"

# --- FILTROS SIMPLES (PILLOW) ---

class FiltroCinza(Filtro):
    def processar(self, caminho_imagem):
        img = Image.open(caminho_imagem)
        return ImageOps.grayscale(img)

class FiltroPretoBranco(Filtro):
    def processar(self, caminho_imagem):
        img = Image.open(caminho_imagem)
        img_cinza = ImageOps.grayscale(img)
        return img_cinza.point(lambda x: 0 if x < 128 else 255, '1')

class FiltroNegativa(Filtro):
    def processar(self, caminho_imagem):
        img = Image.open(caminho_imagem).convert("RGB")
        return ImageOps.invert(img)

class FiltroBlurred(Filtro):
    def processar(self, caminho_imagem):
        img = Image.open(caminho_imagem)
        return img.filter(ImageFilter.GaussianBlur(radius=5))

# --- FILTROS COMPLEXOS (OPENCV) ---

class FiltroContorno(Filtro):
    def processar(self, caminho_imagem):
        pil_img = Image.open(caminho_imagem).convert('RGB')
        cv_img = np.array(pil_img)
        cv_img = cv_img[:, :, ::-1].copy() 

        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        edges = cv2.Canny(blurred, 50, 150)
        edges_inverted = cv2.bitwise_not(edges)

        return Image.fromarray(edges_inverted)

class FiltroCartoon(Filtro):
    def processar(self, caminho_imagem):
        pil_img = Image.open(caminho_imagem).convert('RGB')
        cv_img = np.array(pil_img)
        cv_img = cv_img[:, :, ::-1].copy()

        color = cv2.bilateralFilter(cv_img, 9, 300, 300)
        gray = cv2.cvtColor(cv_img, cv2.COLOR_BGR2GRAY)
        gray = cv2.medianBlur(gray, 7)
        edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C,
                                      cv2.THRESH_BINARY, 9, 9)
        cartoon = cv2.bitwise_and(color, color, mask=edges)
        cartoon_rgb = cv2.cvtColor(cartoon, cv2.COLOR_BGR2RGB)
        
        return Image.fromarray(cartoon_rgb)