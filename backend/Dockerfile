FROM python:3.11-slim

WORKDIR /app

# Installer PyTorch + autres dépendances
COPY requirements.txt .
RUN pip install torch==2.0.1 --index-url https://download.pytorch.org/whl/cpu && \
    pip install -r requirements.txt

# Copier le code backend
COPY . .

# Exposer le port 8000
EXPOSE 8000

# Lancer FastAPI sans reload pour prod
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
