FROM python:3.11-slim

# bibliotheque systeme necessaire a LightGBM
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# 1) les dependances d'abord : cette couche reste en cache tant que requirements ne change pas
COPY requirements-api.txt .
RUN pip install --no-cache-dir --default-timeout=300 --retries 10 -r requirements-api.txt

# 2) le code et le modele ensuite : ils changent plus souvent
COPY src/features.py src/features.py
COPY api/ api/
COPY model_export/ model_export/
ENV MODELE_DIR=/app/model_export

# 3) securite : le conteneur ne tourne pas en root
RUN useradd --create-home appuser
USER appuser

EXPOSE 8000
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
