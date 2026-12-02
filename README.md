# 🔐 Bloco de Notas Seguro (Criptografia + Assinatura Digital)

Este projeto é uma aplicação desktop desenvolvida em Python para criptografar mensagens de texto, fotos e vídeos curtos com o mais alto padrão de segurança. O grande diferencial é o foco em **Segurança da Informação (AppSec)**, utilizando criptografia híbrida, assinatura digital anti-falsificação e testes automatizados de intrusão.

## 🚀 Funcionalidades (V2.0)
- **Criptografia Híbrida:** RSA-2048 (para proteger a chave) + AES-256-GCM (para criptografar o conteúdo).
- **Assinatura Digital (RSA-PSS):** Garante a autenticidade. O destinatário tem a certeza matemática de quem enviou o arquivo, bloqueando ataques Man-in-the-Middle (Phishing).
- **Proteção de Chave Privada:** O arquivo `.pem` da chave privada é gerado usando `BestAvailableEncryption` (PBKDF2), exigindo uma senha mestra para ser usado.
- **Zero Rastros no Disco:** Textos e mídias são compactados em um arquivo ZIP diretamente na **memória RAM** (`io.BytesIO`), não deixando arquivos temporários no HD.
- **Interface Gráfica:** Desenvolvida com Tkinter, simulando um bloco de notas.

## 🧪 Testes de Qualidade e Segurança (QA)
Para provar a eficácia do app, foi criada uma suíte de auditoria (`test_seguranca.py`) que simula 5 cenários de ataques cibernéticos:
1. ✅ **Fluxo Legítimo:** Acesso autorizado e leitura da mensagem.
2. 🛑 **Tampering (Adulteração):** Alteração de 1 bit do arquivo é detectada pelo AES-GCM.
3. 🛑 **Man-in-the-Middle (Falsificação):** Assinatura forjada por um impostor é bloqueada pelo RSA-PSS.
4. 🛑 **Key Theft (Roubo de Chave):** Tentativa de usar a chave privada com senha errada é negada.
5. 🛑 **Vazamento em Disco:** Confirmação de que nenhum arquivo temporário fica no HD.

## ⚙️ Como executar o projeto
1. Clone o repositório.
2. Crie e ative um ambiente virtual:
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate

   🧠 Desafios Técnicos Superados
Gerenciamento de Memória: Resolução do erro ZIP archive closed ajustando o escopo da memória.

Configuração de Ambiente: Contorno de erros de certificado SSL (mirrors) e configuração correta do VS Code.

Versionamento: Resolução de conflitos de merge e git rebase no Git/GitHub.

Gerenciamento de Chaves: Entendimento prático sobre geração, distribuição e armazenamento seguro de chaves públicas e privadas.

📄 Licenciamento
Este projeto é distribuído sob Licença Dupla (Dual Licensing):

MIT License: Para uso livre, permissivo e flexível.

GNU GPLv3: Para garantir que quaisquer modificações ou derivações deste projeto permaneçam de código aberto.

⚠️ Aviso Ético: O autor não compactua com o uso deste software para atividades ilegais, como extorsão ou invasão de privacidade. O uso é de inteira responsabilidade do usuário.