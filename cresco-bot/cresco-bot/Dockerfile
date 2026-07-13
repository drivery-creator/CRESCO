FROM python:3.11

WORKDIR /app

# Actualizar pip e instalar dependencias directamente
RUN pip install --no-cache-dir --upgrade pip

COPY src/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

CMD ["python", "src/main.py"]
