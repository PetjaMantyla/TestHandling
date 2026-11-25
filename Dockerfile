FROM python:3.13-slim
WORKDIR /app
COPY testikirja.py ./
COPY static ./static
ENV TESTIKIRJA_JUURI=/projektit PYTHONUNBUFFERED=1
EXPOSE 8765
HEALTHCHECK --interval=60s --timeout=5s CMD python3 -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8765/api/tiedostot', timeout=4)"
CMD ["python3", "testikirja.py", "palvele"]
