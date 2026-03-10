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

# Stage 2: Build SQLite
FROM amazonlinux:2 as sqlite-builder

# Install build dependencies
RUN yum update -y && \
    yum groupinstall -y "Development Tools" && \
    yum install -y \
    wget \
    tar \
    gzip && \
    yum clean all

# Build SQLite from source
RUN wget https://www.sqlite.org/2023/sqlite-autoconf-3410100.tar.gz && \
    tar -xzvf sqlite-autoconf-3410100.tar.gz && \
    cd sqlite-autoconf-3410100 && \
    ./configure --prefix=/usr/local && \
    make && \
    make install && \
    cd .. && \
    rm -rf sqlite-autoconf-3410100*

# Stage 3: Final image
FROM amazonlinux:2

# Copy Python from python-builder
COPY --from=python-builder /usr/local/openssl /usr/local/openssl
COPY --from=python-builder /usr/local /usr/local

# Copy SQLite from sqlite-builder
COPY --from=sqlite-builder /usr/local/bin/sqlite3 /usr/local/bin/sqlite3
COPY --from=sqlite-builder /usr/local/lib /usr/local/lib

# Set up environment variables
ENV PATH="/usr/local/bin:${PATH}"
ENV LD_LIBRARY_PATH=/usr/local/openssl/lib:$LD_LIBRARY_PATH
ENV LDFLAGS="-L/usr/local/openssl/lib -Wl,-rpath,/usr/local/openssl/lib"

# Create symlinks for Python
RUN ln -sf /usr/local/bin/python3.12 /usr/bin/python3 && \
    ln -sf /usr/local/bin/pip3.12 /usr/bin/pip3

# Install runtime dependencies
RUN yum update -y && \
    yum install -y \
    gcc \
    gcc-c++ \
    libuv \
    openssl-devel \
    python3-devel && \
    yum clean all && \
    rm -rf /var/cache/yum \
    /var/tmp/* \
    /tmp/* \
    /var/log/*

# Install minimal Python requirements
RUN pip3 install --no-cache-dir boto3==1.28.0 awslambdaric

# Set PYTHONPATH
ENV PYTHONPATH=/usr/local/lib/python3.12/site-packages:/usr/lib/python3.12/site-packages

# Copy lambda function code
COPY lambdas/execute_sql/ /var/task/

WORKDIR /var/task

# Set entrypoint and command     
ENTRYPOINT [ "/usr/bin/python3", "-m", "awslambdaric" ]
CMD [ "app.lambda_handler" ]

# Verification step for SQLite
RUN sqlite3 --version && \
    ls -la /usr/local/bin/sqlite3
