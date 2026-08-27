# Floating base tag: no digest pin, build is not reproducible and silently
# drifts onto whatever "3.9" resolves to on rebuild.
FROM python:3.9

# Secret baked into an image layer via ARG/ENV — recoverable from `docker
# history` or any layer export even if a later stage tries to unset it.
ARG ADMIN_BOOTSTRAP_PASSWORD=Admin123!
ENV ADMIN_BOOTSTRAP_PASSWORD=$ADMIN_BOOTSTRAP_PASSWORD

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .

# No USER directive: container runs as root by default.

EXPOSE 5000
CMD ["python", "app.py"]
