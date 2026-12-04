FROM python:3.12-slim
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-eng tesseract-ocr-fra && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /app/requirements.txt
COPY industrial_mining/requirements.txt /app/industrial-requirements.txt
COPY autonomous_mining/requirements-optional.txt /app/optional-requirements.txt
RUN pip install --no-cache-dir -r requirements.txt -r industrial-requirements.txt -r optional-requirements.txt && useradd --uid 10001 --create-home miner && mkdir /data && chown miner /data
COPY . /app
USER miner
VOLUME ["/data"]
ENTRYPOINT ["python","-m","autonomous_mining","--store","/data/store"]
CMD ["run","--config","/app/autonomous_mining/config.example.json","--interval","60"]
