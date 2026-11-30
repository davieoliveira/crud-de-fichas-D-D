# Crônicas & Dados v2 — Sistema Django de Fichas de D&D

## Como executar
1. Crie e ative um ambiente virtual:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
2. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
3. Crie o banco de dados e popule o Silas:
   ```bash
   python manage.py makemigrations fichas
   python manage.py migrate
   python manage.py seed_silas
   ```
4. Inicie o servidor:
   ```bash
   python manage.py runserver
   ```
