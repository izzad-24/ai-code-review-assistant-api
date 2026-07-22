# ── Base image ─────────────────────────────────────────────────────────────────
# python:3.11-slim is the official Python image stripped of unnecessary tools.
# 'slim' keeps the image small (~130MB vs ~900MB for the full image).
FROM python:3.11-slim

# ── Working directory ──────────────────────────────────────────────────────────
# All subsequent commands run from /app inside the container.
# This is the container's equivalent of your project root.
WORKDIR /app

# ── Install dependencies BEFORE copying code ───────────────────────────────────
# This is the most important Docker optimisation pattern: LAYER CACHING.
# Docker builds images in layers — one layer per instruction.
# If requirements.txt hasn't changed, Docker reuses the cached pip install layer.
# Your code changes constantly; your dependencies don't.
# Copy deps first → install → then copy code.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── Copy application code ──────────────────────────────────────────────────────
# Only the app/ folder is needed at runtime.
# Everything else was excluded by .dockerignore.
COPY app/ ./app/

# ── Expose the port ────────────────────────────────────────────────────────────
# Documents which port the container listens on.
# Does NOT publish it to the host — docker-compose handles that.
EXPOSE 8000

# ── Start the server ───────────────────────────────────────────────────────────
# CRITICAL: --host 0.0.0.0 is required inside Docker.
# Without it, uvicorn defaults to 127.0.0.1 (loopback only).
# Inside a container, 127.0.0.1 means "inside the container" — unreachable from outside.
# 0.0.0.0 means "listen on all interfaces" — allows port mapping to work.
# No --reload in production — file watching makes no sense in a container.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]