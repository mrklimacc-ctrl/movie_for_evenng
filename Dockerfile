FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY config.py films.py logger.py telegram_bot.py ./
COPY repository/ ./repository/

CMD ["python", "telegram_bot.py"]
