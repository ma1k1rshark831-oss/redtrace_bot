FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN git clone https://github.com/kaifcodec/phonsint.git /tmp/phonsint && \
    pip install --no-cache-dir -e /tmp/phonsint

COPY bot.py lookup.py ./

CMD ["python", "bot.py"]
