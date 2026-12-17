# Qualification only, not a reproducible production lock.
ARG BASE_IMAGE
FROM ${BASE_IMAGE}
ARG SOURCE_COMMIT
LABEL org.opencontainers.image.revision=${SOURCE_COMMIT}
ENV DEBIAN_FRONTEND=noninteractive PYTHONDONTWRITEBYTECODE=1
RUN apt-get update -qq && apt-get install -y --no-install-recommends \
    python3 python3-venv python3-dev build-essential pkg-config \
    libcairo2-dev libpango1.0-dev ffmpeg espeak-ng \
    libavcodec-dev libavdevice-dev libavfilter-dev libavformat-dev \
    libavutil-dev libswresample-dev libswscale-dev \
    texlive-latex-base texlive-latex-recommended texlive-latex-extra \
    texlive-fonts-recommended dvisvgm fonts-dejavu-core time \
    && rm -rf /var/lib/apt/lists/*
COPY qualification/native/requirements.in /tmp/requirements.in
RUN python3 -m venv /opt/pa && /opt/pa/bin/pip install -r /tmp/requirements.in \
    && /opt/pa/bin/pip check && /opt/pa/bin/pip freeze > /opt/requirements-resolved.txt \
    && dpkg-query -W > /opt/os-packages.txt
WORKDIR /app
COPY physics_autopilot /app/physics_autopilot
COPY qualification/p1 /app/qualification/p1
ENV PATH=/opt/pa/bin:$PATH PYTHONPATH=/app HOME=/work XDG_CACHE_HOME=/work/cache
RUN mkdir -p /work && chown 10001:10001 /work
USER 10001:10001
ENTRYPOINT ["/bin/bash","-ec"]
