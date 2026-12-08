# Debian 13 "trixie" ships OpenSSL 3.5, which has ML-KEM. Python in this
# image is linked against it, so uvicorn's TLS can use X25519MLKEM768.
FROM python:3.13-slim-trixie
RUN apt-get update && apt-get install -y --no-install-recommends openssl \
    && rm -rf /var/lib/apt/lists/*
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
COPY openssl-pq.cnf start.sh smoke_test.py ./
# Users database and the session-signing secret live here; mount a volume to keep them.
ENV DATA_DIR=/data
RUN mkdir -p /data
ENV OPENSSL_CONF=/srv/openssl-pq.cnf
ENV PORT=7654
EXPOSE 7654
CMD ["sh", "/srv/start.sh"]
