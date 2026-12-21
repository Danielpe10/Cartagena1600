# Cartagena 1600 game server (play_server.py): the dependencies only.
# The code is NOT in the image: compose.yaml bind-mounts a worktree at /app at run time, so one image serves any
# worktree, and logs/ lands in that worktree on the host. Rebuild only when requirements.txt changes.
# See docs/project/DOCKER.md.
FROM python:3.12-slim

# tzdata: the run folders are named by the local time (run_record.py); compose.yaml sets TZ.
RUN apt-get update \
 && apt-get install -y --no-install-recommends tzdata \
 && rm -rf /var/lib/apt/lists/*

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && rm /tmp/requirements.txt

# PYTHONDONTWRITEBYTECODE: no __pycache__ written into the mounted worktree from inside the container.
ENV PYTHONIOENCODING=utf-8 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN useradd --create-home --uid 1000 --shell /usr/sbin/nologin game
USER game
WORKDIR /app

EXPOSE 5000
CMD ["python", "play_server.py", "--spectate", "--start", "1586", "--no-browser", "--host", "0.0.0.0"]
