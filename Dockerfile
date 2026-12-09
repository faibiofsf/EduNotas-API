# Imagem base extremamente leve baseada em Alpine Linux
FROM python:3.11-slim
# Otimizacoes de runtime do Python
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
WORKDIR /app
# Copia e instala dependencias em camada separada para aproveitar cache
COPY requirements.txt /app/
RUN pip install --no-cache-dir -r requirements.txt
# Copia o restante do codigo-fonte da aplicacao
COPY . /app/
# Porta padrao da aplicacao
EXPOSE 5000
# Execucao via servidor WSGI de producao (Gunicorn)
CMD ["sh", "-c", "uvicorn main:app --app-dir app --host 0.0.0.0 --port ${PORT:-5000}"]