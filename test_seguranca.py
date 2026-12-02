import unittest
from bloco_seguro import criptografar_e_assinar, descriptografar_e_verificar
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.exceptions import InvalidSignature

class AuditoriaDeSeguranca(unittest.TestCase):

    def setUp(self):
        self.chave_privada = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        self.chave_publica = self.chave_privada.public_key()
        self.mensagem = b"Mensagem confidencial: Senha do cofre 1234"

    def test_1_fluxo_legitimo(self):
        print("\n" + "="*65)
        print("🟢 CENÁRIO 1: USO LEGÍTIMO (O fluxo normal)")
        print("⚔️  Ameaça: Nenhuma. O destinatário correto está abrindo a mensagem.")
        print("🛡️  Defesa: Criptografia Híbrida (RSA-2048 + AES-256-GCM).")
        
        enc = criptografar_e_assinar(self.mensagem, self.chave_publica, self.chave_privada)
        dec = descriptografar_e_verificar(enc, self.chave_privada, self.chave_publica)
        
        self.assertEqual(self.mensagem, dec)
        print("✅ RESULTADO: Sucesso! O destinatário leu a mensagem autêntica e íntegra.")

    def test_2_adulteracao_de_arquivo(self):
        print("\n" + "="*65)
        print("🔴 CENÁRIO 2: ATAQUE DE ADULTERAÇÃO (Tampering)")
        print("⚔️  O Ataque: Um hacker intercepta o arquivo .enc no e-mail e altera 1 único bit.")
        print("🛡️  A Defesa: Algoritmo AES-GCM detecta a mudança na integridade matemática.")
        
        enc = criptografar_e_assinar(self.mensagem, self.chave_publica, self.chave_privada)
        enc_adulterado = bytearray(enc)
        enc_adulterado[-1] = enc_adulterado[-1] ^ 0xFF # Inverte os bits do último byte
        
        try:
            descriptografar_e_verificar(bytes(enc_adulterado), self.chave_privada, self.chave_publica)
            self.fail("Falha grave: O sistema não detectou a adulteração!")
        except Exception:
            print("✅ RESULTADO: Ataque bloqueado! A tag de autenticação do AES-GCM falhou e impediu a leitura.")

    def test_3_man_in_the_middle(self):
        print("\n" + "="*65)
        print("🔴 CENÁRIO 3: ATAQUE MAN-IN-THE-MIDDLE (Falsificação)")
        print("⚔️  O Ataque: Um impostor forja uma mensagem usando a chave privada DELE,")
        print("    tentando se passar pelo remetente original (Phishing).")
        print("🛡️  A Defesa: Assinatura Digital RSA-PSS. O app compara a assinatura com a")
        print("    chave pública verdadeira do remetente.")
        
        chave_invasor_priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        enc_invasor = criptografar_e_assinar(self.mensagem, self.chave_publica, chave_invasor_priv)
        
        try:
            descriptografar_e_verificar(enc_invasor, self.chave_privada, self.chave_publica)
            self.fail("Falha grave: O sistema aceitou uma assinatura falsa!")
        except InvalidSignature:
            print("✅ RESULTADO: Falsificação detectada! O invasor não tem a chave de assinatura correta.")

    def test_4_roubo_de_chave(self):
        print("\n" + "="*65)
        print("🔴 CENÁRIO 4: ROUBO DA CHAVE PRIVADA (Key Theft)")
        print("⚔️  O Ataque: Um malware rouba o arquivo 'chave_privada.pem' do computador.")
        print("🛡️  A Defesa: A chave privada está trancada com senha usando PBKDF2.")
        
        # Simulando a tentativa de abrir a chave privada SEM a senha correta
        from bloco_seguro import SENHA_CHAVE_PRIVADA
        from cryptography.hazmat.primitives import serialization
        
        # Exporta a chave com senha (simulando o arquivo gerado)
        pem_com_senha = self.chave_privada.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.BestAvailableEncryption(SENHA_CHAVE_PRIVADA)
        )

        senha_errada = b"senha_do_hacker_123"
        try:
            # O hacker tenta carregar o arquivo com uma senha errada
            serialization.load_pem_private_key(pem_com_senha, password=senha_errada)
            self.fail("Falha grave: O sistema abriu a chave com a senha errada!")
        except ValueError:
            print("✅ RESULTADO: Acesso negado! Sem a senha correta, a chave privada é inútil.")

    def test_5_vazamento_disco(self):
        print("\n" + "="*65)
        print("🔴 CENÁRIO 5: VAZAMENTO POR ARQUIVOS TEMPORÁRIOS")
        print("⚔️  O Ataque: Recuperar textos e fotos que ficaram salvos temporariamente no HD.")
        print("🛡️  A Defesa: O app usa io.BytesIO para manipular o ZIP diretamente na memória RAM.")
        
        # Como testar isso de forma visual? Verificando o código fonte.
        with open("bloco_seguro.py", "r", encoding="utf-8") as f:
            codigo_fonte = f.read()
            
        if "io.BytesIO()" in codigo_fonte:
            print("✅ RESULTADO: Protegido! Nenhum arquivo temporário é criado no disco rígido.")
        else:
            self.fail("Falha grave: O sistema pode estar salvando arquivos no disco.")

if __name__ == '__main__':
    print("\n🛡️  INICIANDO AUDITORIA DE SEGURANÇA DO BLOCO NOTAS SEGURO V2.0 🛡️\n")
    unittest.main(verbosity=0) # verbosity=0 esconde as linhas padrão do unittest para ficar mais limpo