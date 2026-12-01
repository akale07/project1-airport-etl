FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY pipeline.py .
COPY data/ data/
COPY tests/ tests/

RUN mkdir -p output

CMD ["python", "pipeline.py"]
