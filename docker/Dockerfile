FROM python:3.11-slim
ENV DEBIAN_FRONTEND=noninteractive
RUN pip install --no-cache-dir flask==3.0.3
RUN mkdir -p /app/templates /opt
COPY docker/app.py /app/app.py
COPY docker/scenario.py /app/scenario.py
COPY docker/templates/ /app/templates/
COPY docker/generate_flags.py /opt/generate_flags.py
COPY docker/entrypoint.sh /opt/entrypoint.sh
RUN chmod +x /opt/entrypoint.sh
WORKDIR /app
EXPOSE 5000
ENTRYPOINT ["/opt/entrypoint.sh"]
