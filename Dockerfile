FROM python:3.11-slim-bookworm
ENV PYTHONUNBUFFERED=1 HOME=/home/user
WORKDIR /home/user/app
COPY packages.txt requirements.txt ./
RUN apt-get update && xargs -a packages.txt apt-get install -y --no-install-recommends && rm -rf /var/lib/apt/lists/* && pip install --no-cache-dir -r requirements.txt && useradd -m -u 1000 user && chown -R user:user /home/user
COPY --chown=user:user . .
USER user
EXPOSE 7860
CMD ["streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=7860", "--server.maxUploadSize=50", "--server.headless=true"]
