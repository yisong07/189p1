FROM postgres:15-bookworm

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV POSTGRES_USER=postgres
ENV POSTGRES_PASSWORD=postgres
ENV POSTGRES_DB=opportunity_db
ENV DATABASE_URL=postgresql://postgres:postgres@localhost:5432/opportunity_db
ENV SECRET_KEY=dev-secret-key-change-in-production
ENV ALGORITHM=HS256
ENV ACCESS_TOKEN_EXPIRE_MINUTES=1440

RUN apt-get update && apt-get install -y --no-install-recommends --fix-missing \
    python3 \
    python3-pip \
    python3-venv \
    gcc \
    git \
    && rm -rf /var/lib/apt/lists/*

RUN python3 -m venv /venv
ENV PATH="/venv/bin:$PATH"

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN chmod +x entrypoint.sh

RUN git config --global user.email "docker@example.com" && git config --global user.name "Docker" && git init && git add -A && git commit -m "Initial commit" --allow-empty

EXPOSE 8000

CMD ["bash", "entrypoint.sh"]