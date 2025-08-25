# CAN Network Simulator Container
FROM ubuntu:22.04

ENV DEBIAN_FRONTEND=noninteractive

# Instala apenas o necessário para simulação
RUN apt-get update && apt-get install -y \
    python3 \
    python3-pip \
    iproute2 \
    && rm -rf /var/lib/apt/lists/*

# Instala Flask para web interface
RUN pip3 install flask

# Cria diretório de trabalho
WORKDIR /app

# Copia scripts
COPY setup-vcan.sh /app/
COPY can-monitor.py /app/
RUN chmod +x /app/setup-vcan.sh

# Expõe porta para web monitor
EXPOSE 8080

CMD ["./setup-vcan.sh"]
