# 🌈 Sistema de Planos de Aula — Creche

Sistema Django para criação e gestão de **Fichas de Planejamento Semanal** da Educação Infantil, com exportação em `.docx` pronta para impressão seguindo o padrão oficial da escola.

---

## ✨ Funcionalidades

- 📋 Criação de Planos Semanais completos (BNCC)
- 🎯 Cadastro de Atividades por dia da semana
- 🏫 Gestão de Escolas e Educadoras
- 📄 **Exportação DOCX** idêntica ao modelo oficial (orientação paisagem, mesclagem de células, rodapé)
- 🎨 Interface com tema infantil colorido
- 💾 Banco de dados local SQLite (sem necessidade de servidor)

---

## 🚀 Como instalar e rodar

### Pré-requisitos
- [Python 3.10+](https://www.python.org/downloads/)
- [Node.js 18+](https://nodejs.org/) — necessário para gerar o DOCX

### 1. Clone o repositório
```bash
git clone https://github.com/SEU_USUARIO/planos-aula-creche.git
cd planos-aula-creche
```

### 2. Crie e ative o ambiente virtual
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux / macOS
python -m venv venv
source venv/bin/activate
```

### 3. Instale as dependências
```bash
# Python
pip install -r requirements.txt

# Node.js (para exportação DOCX)
npm install
```

### 4. Configure o banco de dados
```bash
python manage.py migrate
```

### 5. (Opcional) Crie um superusuário para o admin Django
```bash
python manage.py createsuperuser
```

### 6. Inicie o servidor
```bash
python manage.py runserver
```

Acesse em: **http://localhost:8000**

---

### ▶️ Windows — modo rápido (sem configuração)
Dê dois cliques no `INICIAR.bat`. Ele instala tudo e abre o navegador automaticamente.

---

## 📁 Estrutura do projeto

```
planos_aula/
├── core/                   # Configurações Django
├── planejamento/           # App principal
│   ├── models.py           # Modelos (Escola, Educadora, PlanoSemanal, Atividade)
│   ├── views.py            # Views + exportação DOCX
│   └── urls.py
├── templates/              # Templates HTML com tema infantil
├── static/                 # CSS e JS estáticos
├── gerar_docx.js           # Gerador DOCX via Node.js (biblioteca docx)
├── manage.py
├── requirements.txt
├── package.json
└── INICIAR.bat             # Launcher Windows
```

---

## 📄 Exportação DOCX

O documento gerado segue **exatamente** o modelo oficial da escola:

| Campo | Descrição |
|-------|-----------|
| Orientação | Paisagem (A4) |
| Colunas | Data · Código BNCC · Objetivos · Campo de Experiências · Aspectos Experienciais · Experiências · Recursos |
| Mesclagem | Coluna "Data" mesclada verticalmente por dia |
| Rodapé | Gestora · Pedagoga · Apoio Pedagógico |

---

## 🛠️ Variáveis de ambiente (produção)

Crie um arquivo `.env` na raiz (nunca suba para o GitHub):

```env
SECRET_KEY=sua-chave-secreta-aqui
DEBUG=False
ALLOWED_HOSTS=seudominio.com
```

---

## 📜 Licença

Desenvolvido para uso interno da Secretaria Municipal de Saúde / Educação.
