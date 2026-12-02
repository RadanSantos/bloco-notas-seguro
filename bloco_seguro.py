import os
import io
import zipfile
import tkinter as tk
from tkinter import filedialog, messagebox
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.exceptions import InvalidSignature

SENHA_CHAVE_PRIVADA = b"123456" # Mesma senha do gerar_chaves.py

# ==========================================
# FUNÇÕES DE CRIPTOGRAFIA E ASSINATURA
# ==========================================
def criptografar_e_assinar(dados_bytes, chave_publica, chave_privada):
    # 1. Assina os dados com a chave privada (RSA-PSS)
    assinatura = chave_privada.sign(
        dados_bytes,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
        hashes.SHA256()
    )
    
    # 2. Empacota: [Tamanho da Assinatura (2 bytes)] + [Assinatura] + [Dados]
    payload = len(assinatura).to_bytes(2, "big") + assinatura + dados_bytes

    # 3. Criptografa o pacote com AES e RSA
    chave_aes = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    texto_cifrado = AESGCM(chave_aes).encrypt(nonce, payload, None)
    
    chave_cifrada = chave_publica.encrypt(
        chave_aes,
        padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
    )
    return len(chave_cifrada).to_bytes(2, "big") + chave_cifrada + nonce + texto_cifrado

def descriptografar_e_verificar(dados_arquivo, chave_privada, chave_publica):
    # 1. Descriptografa AES
    tam_chave = int.from_bytes(dados_arquivo[:2], "big")
    chave_cifrada = dados_arquivo[2:2 + tam_chave]
    nonce = dados_arquivo[2 + tam_chave:2 + tam_chave + 12]
    texto_cifrado = dados_arquivo[2 + tam_chave + 12:]
    
    chave_aes = chave_privada.decrypt(
        chave_cifrada,
        padding.OAEP(mgf=padding.MGF1(hashes.SHA256()), algorithm=hashes.SHA256(), label=None)
    )
    payload = AESGCM(chave_aes).decrypt(nonce, texto_cifrado, None)

    # 2. Separa a assinatura dos dados
    tam_assinatura = int.from_bytes(payload[:2], "big")
    assinatura = payload[2:2 + tam_assinatura]
    dados_originais = payload[2 + tam_assinatura:]

    # 3. VERIFICA A ASSINATURA (Se for falsa, levanta a exceção InvalidSignature)
    chave_publica.verify(
        assinatura, dados_originais,
        padding.PSS(mgf=padding.MGF1(hashes.SHA256()), salt_length=padding.PSS.MAX_LENGTH),
        hashes.SHA256()
    )
    return dados_originais

# ==========================================
# INTERFACE GRÁFICA
# ==========================================
class BlocoSeguro:
    def __init__(self, root):
        self.root = root
        self.root.title("Bloco de Notas Seguro V2.0 (Assinado e Criptografado)")
        self.root.geometry("600x500")
        self.arquivos_anexados = []
        
        self.texto = tk.Text(self.root, wrap="word", font=("Arial", 12))
        self.texto.pack(padx=10, pady=10, fill="both", expand=True)
        
        self.lista_anexos = tk.Listbox(self.root, height=4, bg="#f0f0f0")
        self.lista_anexos.pack(padx=10, fill="x")
        
        frame_botoes = tk.Frame(self.root)
        frame_botoes.pack(pady=10)
        
        tk.Button(frame_botoes, text="Anexar Foto/Vídeo", command=self.anexar).pack(side="left", padx=5)
        tk.Button(frame_botoes, text="🔒 Salvar e Assinar", command=self.salvar_cripto, bg="lightblue").pack(side="left", padx=5)
        tk.Button(frame_botoes, text="🔓 Abrir e Verificar", command=self.abrir_cripto, bg="lightgreen").pack(side="left", padx=5)

    def anexar(self):
        arquivos = filedialog.askopenfilenames(title="Selecione fotos ou vídeos pequenos")
        for arq in arquivos:
            self.arquivos_anexados.append(arq)
            self.lista_anexos.insert("end", os.path.basename(arq))

    def carregar_chaves(self):
        with open("chave_publica.pem", "rb") as f:
            pub = serialization.load_pem_public_key(f.read())
        with open("chave_privada.pem", "rb") as f:
            priv = serialization.load_pem_private_key(f.read(), password=SENHA_CHAVE_PRIVADA)
        return pub, priv

    def salvar_cripto(self):
        if not os.path.exists("chave_publica.pem") or not os.path.exists("chave_privada.pem"):
            messagebox.showerror("Erro", "Chaves não encontradas! Rode gerar_chaves.py primeiro.")
            return
            
        try:
            pub, priv = self.carregar_chaves()
        except Exception:
            messagebox.showerror("Erro", "Senha da chave privada incorreta!")
            return

        zip_buffer = io.BytesIO()
        with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
            zf.writestr("mensagem.txt", self.texto.get("1.0", "end-1c"))
            for caminho in self.arquivos_anexados:
                zf.write(caminho, arcname=os.path.basename(caminho))
                
        dados_criptografados = criptografar_e_assinar(zip_buffer.getvalue(), pub, priv)

        arquivo_saida = filedialog.asksaveasfilename(defaultextension=".enc", filetypes=[("Arquivo Criptografado", "*.enc")])
        if arquivo_saida:
            with open(arquivo_saida, "wb") as f:
                f.write(dados_criptografados)
            messagebox.showinfo("Sucesso", "Arquivo criptografado E ASSINADO com sucesso!")

    def abrir_cripto(self):
        if not os.path.exists("chave_publica.pem") or not os.path.exists("chave_privada.pem"):
            messagebox.showerror("Erro", "Chaves não encontradas!")
            return
            
        try:
            pub, priv = self.carregar_chaves()
        except Exception:
            messagebox.showerror("Erro", "Senha da chave privada incorreta!")
            return

        arquivo_enc = filedialog.askopenfilename(
            title="Selecione o arquivo .enc", initialdir=os.path.expanduser("~/Desktop"),
            filetypes=[("Arquivo Criptografado", "*.enc"), ("Todos os arquivos", "*.*")]
        )
        if not arquivo_enc: return

        try:
            with open(arquivo_enc, "rb") as f:
                dados_arquivo = f.read()

            # Descriptografa e verifica a assinatura
            dados_zip = descriptografar_e_verificar(dados_arquivo, priv, pub)
            
            pasta_saida = os.path.join(os.path.expanduser("~/Desktop"), "Mensagens_Recebidas")
            if not os.path.exists(pasta_saida):
                os.makedirs(pasta_saida)
                
            with zipfile.ZipFile(io.BytesIO(dados_zip)) as zf:
                zf.extractall(pasta_saida)
                if "mensagem.txt" in zf.namelist():
                    texto_lido = zf.read("mensagem.txt").decode("utf-8")
                    self.texto.delete("1.0", "end")
                    self.texto.insert("1.0", texto_lido)
                
            messagebox.showinfo("Segurança Máxima", f"Mensagem autêntica e íntegra!\nExtraída para:\n{pasta_saida}")
                
        except InvalidSignature:
            messagebox.showerror("PERIGO: FALSIFICAÇÃO DETECTADA", "A assinatura digital é INVÁLIDA! O arquivo foi alterado ou enviado por um impostor. Não confie neste conteúdo.")
        except Exception as e:
            messagebox.showerror("Erro", "Falha ao abrir. Chave incorreta ou arquivo corrompido.")

if __name__ == "__main__":
    root = tk.Tk()
    app = BlocoSeguro(root)
    root.mainloop()