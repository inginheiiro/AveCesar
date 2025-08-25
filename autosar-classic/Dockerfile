# AUTOSAR Classic Development Container
FROM ubuntu:22.04

# Evita prompts interativos
ENV DEBIAN_FRONTEND=noninteractive

# Instala dependências essenciais
RUN apt-get update && apt-get install -y \
    build-essential \
    cmake \
    git \
    python3 \
    python3-pip \
    can-utils \
    vim \
    nano \
    gdb \
    valgrind \
    wget \
    curl \
    unzip \
    file \
    lsof \
    net-tools \
    iputils-ping \
    libncurses5-dev \
    libxml2-dev \
    && rm -rf /var/lib/apt/lists/*

# Instala ARM toolchain para cross-compilation (x64 host -> ARM target)
RUN wget -q https://developer.arm.com/-/media/Files/downloads/gnu-a/10.3-2021.07/binrel/gcc-arm-10.3-2021.07-x86_64-aarch64-none-elf.tar.xz \
    && tar -xf gcc-arm-10.3-2021.07-x86_64-aarch64-none-elf.tar.xz -C /opt \
    && rm gcc-arm-10.3-2021.07-x86_64-aarch64-none-elf.tar.xz

# Adiciona toolchain ao PATH (roda em x64, gera código ARM)
ENV PATH="/opt/gcc-arm-10.3-2021.07-x86_64-aarch64-none-elf/bin:${PATH}"

# Instala também GCC nativo x64 para desenvolvimento local
RUN apt-get update && apt-get install -y \
    gcc-multilib \
    g++-multilib

# Clone openAUTOSAR Classic Platform (Fork of Arctic Core)
WORKDIR /opt
RUN git clone --depth 1 https://github.com/openAUTOSAR/classic-platform.git arctic-core || \
    (echo "Primary repo failed, trying alternative..." && \
     git clone --depth 1 https://github.com/Da-Vinci-Engineering/openAUTOSAR.git arctic-core) || \
    (echo "Both repos failed, creating minimal structure..." && \
     mkdir -p arctic-core/include \
              arctic-core/system/Os/rtos/inc \
              arctic-core/boards/linux \
              arctic-core/boards/no_os)

# Instala Python dependencies para AUTOSAR tools
RUN pip3 install \
    cantools \
    python-can \
    matplotlib \
    numpy \
    flask \
    jinja2

# Cria diretório de trabalho
WORKDIR /workspace

# Copia scripts de desenvolvimento
COPY start-dev.sh /usr/local/bin/
COPY autosar-config.py /usr/local/bin/
COPY build-targets.sh /usr/local/bin/
RUN chmod +x /usr/local/bin/start-dev.sh /usr/local/bin/build-targets.sh

# Configuração do ambiente
ENV AUTOSAR_ROOT=/opt/arctic-core
ENV WORKSPACE=/workspace

# Expõe porta para debug server
EXPOSE 8081

# Script de inicialização
CMD ["/usr/local/bin/start-dev.sh"]