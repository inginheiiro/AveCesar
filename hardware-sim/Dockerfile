# Hardware Simulator Container
FROM python:3.9-slim

# Install required packages
RUN apt-get update && apt-get install -y \
    socat \
    netcat-openbsd \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Python packages
RUN pip3 install --no-cache-dir flask

# Create working directories
WORKDIR /hardware
RUN mkdir -p tools scripts

# Copy scripts
COPY scripts/hw-simulator.sh /usr/local/bin/
RUN chmod +x /usr/local/bin/hw-simulator.sh

# Copy Python tools
COPY tools/*.py /hardware/tools/

# Expose ports
EXPOSE 8081 8082 8083 8084 8085 8086

CMD ["/usr/local/bin/hw-simulator.sh"]
