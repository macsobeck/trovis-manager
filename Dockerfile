FROM python:3.12-slim
LABEL org.opencontainers.image.title="TROVIS MANAGER" \
      org.opencontainers.image.version="1.0.6" \
      org.opencontainers.image.source="https://github.com/macsobeck/trovis-manager"
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
RUN groupadd --system --gid 10001 trovis && useradd --system --uid 10001 --gid trovis trovis \
    && mkdir /data && chown trovis:trovis /data
COPY app.py service.py configuration.py controllers.py modbus.py native_config.py registers.py schedule_rules.py simulator.py profile.json profile_214.json config_catalog.json config_catalog_214.json LICENSE /app/
COPY static/ /app/static/
COPY packaging/docker/healthcheck.py /app/healthcheck.py
USER trovis
EXPOSE 8791
VOLUME ["/data"]
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s CMD ["python", "-B", "/app/healthcheck.py"]
CMD ["python", "-B", "app.py", "--server", "--port", "8791", "--data-dir", "/data"]
