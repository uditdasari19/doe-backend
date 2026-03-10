# Stage 1: Build Python
FROM amazonlinux:2 as python-builder

# Install development tools and dependencies
RUN yum update -y && \
    yum groupinstall -y "Development Tools" && \
    yum install -y \
    bzip2-devel \
    libffi-devel \
    wget \
    tar \
    gzip && \
    yum clean all

# Install OpenSSL 1.1.1
RUN wget https://www.openssl.org/source/openssl-1.1.1w.tar.gz && \
    tar -xzvf openssl-1.1.1w.tar.gz && \
    cd openssl-1.1.1w && \
    ./config --prefix=/usr/local/openssl --openssldir=/usr/local/openssl && \
    make && \
    make install && \
    cd .. && \
    rm -rf openssl-1.1.1w*

# Install Python 3.9 with new OpenSSL
RUN wget https://www.python.org/ftp/python/3.9.0/Python-3.9.0.tgz && \
    tar xzf Python-3.9.0.tgz && \
    cd Python-3.9.0 && \
    ./configure \
        --enable-optimizations \
        --with-openssl=/usr/local/openssl \
        --with-openssl-rpath=/usr/local/openssl/lib && \
    make && \
    make altinstall && \
    cd .. && \
    rm -rf Python-3.9.0 Python-3.9.0.tgz

# Stage 2: Build Lean
FROM amazonlinux:2 as lean-builder

# Install build dependencies
RUN yum update -y && \
    yum groupinstall -y "Development Tools" && \
    amazon-linux-extras install -y epel && \
    yum install -y \
    git \
    cmake3 \
    ccache \
    llvm-devel \
    clang-devel \
    make \
    openssl-devel \
    gmp-devel \
    zlib-devel \
    libuv-devel \
    wget \
    tar \
    gzip && \
    alternatives --install /usr/local/bin/cmake cmake /usr/bin/cmake3 20 && \
    ln -sf /usr/bin/cmake3 /usr/bin/cmake && \
    yum clean all

# Build Lean with all components
WORKDIR /lean4-build
RUN git clone --branch v4.3.0 --depth 1 https://github.com/leanprover/lean4 . && \
    mkdir -p build/release && \
    cd build/release && \
    cmake ../.. -DCMAKE_BUILD_TYPE=Release \
          -DCMAKE_CXX_COMPILER=clang++ \
          -DCMAKE_C_COMPILER=clang \
          -DCMAKE_INSTALL_PREFIX=/usr/local \
          -DLIB_INSTALL_DIR=/usr/local/lib/lean \
          -DLEAN_BUILD_TYPE=Release && \
    make -j$(nproc) && \
    make stage0 && \
    make stage1 && \
    make install

# Stage 3: Final image
FROM python:3.9-slim AS base

# Install curl to fetch get-pip.py
RUN apt-get update && apt-get install -y curl

# Copy Python from python-builder
COPY --from=python-builder /usr/local/openssl /usr/local/openssl
COPY --from=python-builder /usr/local /usr/local

# Copy Lean from lean-builder
COPY --from=lean-builder /usr/local /usr/local

# Set up Lean environment with explicit library paths
ENV PATH="/usr/local/bin:${PATH}"
ENV LEAN_PATH="/usr/local/lib/lean"
ENV LEAN_SRC_PATH="/usr/local/lib/lean"

# Create symlinks for Python
RUN ln -sf /usr/local/bin/python3.9 /usr/bin/python3 && \
    ln -sf /usr/local/bin/pip3.9 /usr/bin/pip3

# Ensure pip is installed correctly (using get-pip.py)
RUN curl https://bootstrap.pypa.io/get-pip.py -o /tmp/get-pip.py && \
    python3 /tmp/get-pip.py && \
    rm -f /tmp/get-pip.py

# Verify Python installation
RUN python3 --version && pip3 --version

# Set OpenSSL environment variables
ENV LD_LIBRARY_PATH=/usr/local/openssl/lib:$LD_LIBRARY_PATH
ENV LDFLAGS="-L/usr/local/openssl/lib -Wl,-rpath,/usr/local/openssl/lib"

# Install minimal build dependencies using apt-get
RUN apt-get update && \
    apt-get install -y \
    cmake \
    gcc \
    g++ \
    libgmp-dev \
    libuv1-dev \
    libssl-dev \
    python3-dev \
    tar \
    curl \
    make \
    && apt-get clean


# Install Python dependencies
RUN pip3 install --no-cache-dir boto3==1.28.0 awslambdaric PyPDF2 pytesseract pinecone openai requests

# Set PYTHONPATH
ENV PYTHONPATH=/usr/local/lib/python3.9/site-packages:/usr/lib/python3.9/site-packages

# Copy lambda function code
COPY lambdas/execute_lean/ /var/task/
COPY layers/utils/python/ /var/task/utils

WORKDIR /var/task

# Add verification for Lean installation
RUN echo "Verifying Lean installation in final stage:" && \
    ls -la /usr/local/bin/lean && \
    ls -la /usr/local/lib/lean && \
    /usr/local/bin/lean --version

# Set entrypoint and command
ENTRYPOINT [ "/usr/bin/python3", "-m", "awslambdaric" ]
CMD [ "app.lambda_handler" ]
