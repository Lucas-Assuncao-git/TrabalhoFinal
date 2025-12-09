import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk

# Imports das suas classes de lógica
from Gerenciador import Download, Imagem
from Filtros import (
    FiltroCinza, FiltroPretoBranco, FiltroNegativa, 
    FiltroBlurred, FiltroContorno, FiltroCartoon
)

class AppImagem:
    def __init__(self, root):
        self.root = root
        self.root.title("Editor de Imagens - Lab. Programação")
        self.root.geometry("800x600")

        # Variáveis de controle
        self.caminho_original = None
        self.imagem_em_edicao = None  # Imagem base
        self.imagem_preview = None    # Imagem temporária (preview)
        self.downloader = Download()
        
        # Configuração dos filtros
        self.filtros = {
            "Escala de Cinza": FiltroCinza(),
            "Preto e Branco": FiltroPretoBranco(),
            "Negativa": FiltroNegativa(),
            "Blur": FiltroBlurred(),
            "Contorno": FiltroContorno(),
            "Cartoon": FiltroCartoon()
        }

        self._montar_tela()

    def _montar_tela(self):
        # --- PARTE DE CIMA (Buscador) ---
        frame_topo = tk.Frame(self.root, pady=10)
        frame_topo.pack(fill="x")

        btn_local = tk.Button(frame_topo, text="Abrir Arquivo Local", command=self.buscar_local)
        btn_local.pack(side="left", padx=10)

        tk.Label(frame_topo, text="Ou URL:").pack(side="left")
        
        self.entry_url = tk.Entry(frame_topo, width=40)
        self.entry_url.pack(side="left", padx=5)
        
        btn_download = tk.Button(frame_topo, text="Baixar", command=self.baixar_url)
        btn_download.pack(side="left", padx=5)

        # Botão SALVAR (Fica na direita)
        self.btn_salvar = tk.Button(frame_topo, text="Salvar Imagem Final", command=self.salvar_disco, state="disabled", bg="#90EE90")
        self.btn_salvar.pack(side="right", padx=10)

        # --- MEIO (Imagem) ---
        self.frame_img = tk.Frame(self.root, bg="gray")
        self.frame_img.pack(expand=True, fill="both", padx=10, pady=10)
        
        self.lbl_imagem = tk.Label(self.frame_img, text="Nenhuma imagem carregada")
        self.lbl_imagem.pack(expand=True)

        # --- BAIXO (Filtros) ---
        frame_filtros = tk.Frame(self.root, pady=10)
        frame_filtros.pack(fill="x")

        tk.Label(frame_filtros, text="Filtros:").pack(side="left", padx=10)

        # Cria os botões de filtro
        for nome, obj in self.filtros.items():
            btn = tk.Button(
                frame_filtros, 
                text=nome, 
                command=lambda f=obj: self.gerar_preview(f)
            )
            btn.pack(side="left", padx=5)

        # Botão Confirmar
        self.btn_confirmar = tk.Button(frame_filtros, text="Confirmar Filtro", command=self.confirmar_filtro, state="disabled", bg="#ADD8E6")
        self.btn_confirmar.pack(side="right", padx=10)

    # --- FUNÇÕES ---

    def exibir_na_tela(self, pil_img):
        # Redimensiona para caber na tela sem estragar o original
        largura_max, altura_max = 780, 450
        img_copy = pil_img.copy()
        img_copy.thumbnail((largura_max, altura_max))
        
        img_tk = ImageTk.PhotoImage(img_copy)
        self.lbl_imagem.configure(image=img_tk, text="")
        self.lbl_imagem.image = img_tk 

    def carregar_imagem(self, caminho):
        try:
            Imagem(caminho) # Valida
            self.caminho_original = caminho
            self.imagem_em_edicao = Image.open(caminho)
            self.imagem_preview = None
            
            self.exibir_na_tela(self.imagem_em_edicao)
            self.btn_salvar.config(state="normal")
            self.btn_confirmar.config(state="disabled")
            
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def buscar_local(self):
        caminho = filedialog.askopenfilename(filetypes=[("Imagens", "*.jpg *.png")])
        if caminho:
            self.carregar_imagem(caminho)

    def baixar_url(self):
        url = self.entry_url.get()
        if not url: return

        # Sem threading: o programa vai parar aqui até acabar o download
        try:
            # Muda cursor para avisar que está pensando
            self.root.config(cursor="wait")
            self.root.update()
            
            caminho = self.downloader.baixar_imagem(url)
            self.carregar_imagem(caminho)
            
        except Exception as e:
            messagebox.showerror("Erro no Download", str(e))
        finally:
            self.root.config(cursor="")

    def gerar_preview(self, filtro_obj):
        if not self.imagem_em_edicao:
            return
        
        try:
            self.root.config(cursor="wait")
            self.root.update()

            # Salva temp para o filtro ler do disco
            self.imagem_em_edicao.save("temp.png")
            
            # Aplica filtro e pega o resultado (Imagem Pillow)
            img_resultado = filtro_obj.processar("temp.png")
            
            self.imagem_preview = img_resultado
            self.exibir_na_tela(img_resultado)
            
            self.btn_confirmar.config(state="normal")
            
        except Exception as e:
            messagebox.showerror("Erro no Filtro", str(e))
        finally:
            self.root.config(cursor="")

    def confirmar_filtro(self):
        if self.imagem_preview:
            self.imagem_em_edicao = self.imagem_preview
            self.imagem_preview = None
            self.btn_confirmar.config(state="disabled")
            messagebox.showinfo("Sucesso", "Filtro aplicado! Agora você pode salvar ou aplicar outro.")

    def salvar_disco(self):
        if not self.imagem_em_edicao: return
        
        caminho = filedialog.asksaveasfilename(defaultextension=".jpg")
        if caminho:
            self.imagem_em_edicao.save(caminho)
            messagebox.showinfo("Salvo", "Imagem salva com sucesso!")

if __name__ == "__main__":
    root = tk.Tk()
    app = AppImagem(root)
    root.mainloop()