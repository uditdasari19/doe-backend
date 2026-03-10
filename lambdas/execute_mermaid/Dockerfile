# Stage 1: Build Python
FROM amazonlinux:2 as python-builder

# Create a larger temporary directory for yum
RUN mkdir -p /var/cache/yum-large && \
    echo "cachedir=/var/cache/yum-large" >> /etc/yum.conf

# Install development tools and dependencies
RUN yum update -y && \
    yum groupinstall -y "Development Tools" && \
    yum install -y \
    bzip2-devel \
    libffi-devel \
    wget \
    tar \
    gzip && \
    yum clean all && \
    rm -rf /var/cache/yum-large

# Install OpenSSL 1.1.1
RUN wget https://www.openssl.org/source/openssl-1.1.1w.tar.gz && \
    tar -xzvf openssl-1.1.1w.tar.gz && \
    cd openssl-1.1.1w && \
    ./config --prefix=/usr/local/openssl --openssldir=/usr/local/openssl && \
    make && \
    make install && \
    cd .. && \
    rm -rf openssl-1.1.1w*

# Install Python 3.12 with new OpenSSL
RUN wget https://www.python.org/ftp/python/3.12.0/Python-3.12.0.tgz && \
    tar xzf Python-3.12.0.tgz && \
    cd Python-3.12.0 && \
    ./configure \
        --enable-optimizations \
        --with-openssl=/usr/local/openssl \
        --with-openssl-rpath=/usr/local/openssl/lib && \
    make && \
    make altinstall && \
    cd .. && \
    rm -rf Python-3.12.0 Python-3.12.0.tgz

# Stage 2: Node.js and Mermaid Installation
FROM amazonlinux:2

# Copy Python from python-builder
COPY --from=python-builder /usr/local/openssl /usr/local/openssl
COPY --from=python-builder /usr/local /usr/local

# Install Node.js for Mermaid CLI
RUN curl -sL https://rpm.nodesource.com/setup_18.x | bash - && \
    yum install -y nodejs && \
    npm install -g @mermaid-js/mermaid-cli && \
    yum clean all

# Install runtime dependencies (GCC, GMP, OpenSSL)
RUN yum update -y && \
    yum install -y gcc gcc-c++ gmp gmp-devel libuv openssl-devel python3-devel && \
    yum clean all && \
    rm -rf /var/cache/yum /var/tmp/* /tmp/* /var/log/*

# Symlink Python
RUN ln -sf /usr/local/bin/python3.12 /usr/bin/python3 && \
    ln -sf /usr/local/bin/pip3.12 /usr/bin/pip3

# Set OpenSSL environment
ENV LD_LIBRARY_PATH=/usr/local/openssl/lib:$LD_LIBRARY_PATH
ENV LDFLAGS="-L/usr/local/openssl/lib -Wl,-rpath,/usr/local/openssl/lib"

# Install minimal Python requirements
RUN pip3 install --no-cache-dir boto3==1.28.0 awslambdaric

# Set PYTHONPATH
ENV PYTHONPATH=/usr/local/lib/python3.12/site-packages:/usr/lib/python3.12/site-packages

# Copy lambda function code
COPY lambdas/execute_mermaid/ /var/task/

# Set Node path for Mermaid CLI to locate correctly
ENV PATH="/usr/local/bin:${PATH}"

WORKDIR /var/task

# Verify installations
RUN python3 --version && node --version && mmdc --version

# Set entrypoint and command
ENTRYPOINT [ "/usr/bin/python3", "-m", "awslambdaric" ]
CMD [ "app.lambda_handler" ]
