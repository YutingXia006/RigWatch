
FROM python:3.11-slim
 
WORKDIR /app
 
# Dependencies zuerst (besseres Layer Caching)
COPY api/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
 
# rigwatch_ml Package
COPY rigwatch_ml/ ./rigwatch_ml/
 
# Model + Metadaten
COPY models/ ./models/
 
# API
COPY api/main.py .
 
EXPOSE 8000
 
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]