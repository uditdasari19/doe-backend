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

# Stage 2: Final image
FROM amazonlinux:2

# Copy OpenSSL and Python from builder
COPY --from=python-builder /usr/local/openssl /usr/local/openssl
COPY --from=python-builder /usr/local /usr/local

# Create symlinks
RUN ln -sf /usr/local/bin/python3.12 /usr/bin/python3 && \
    ln -sf /usr/local/bin/pip3.12 /usr/bin/pip3

# Set OpenSSL environment variables
ENV LD_LIBRARY_PATH=/usr/local/openssl/lib:$LD_LIBRARY_PATH
ENV LDFLAGS="-L/usr/local/openssl/lib -Wl,-rpath,/usr/local/openssl/lib"

# Install all required packages in a single layer
RUN yum update -y && \
    yum install -y \
    java-17-amazon-corretto-devel \
    gcc \
    gcc-c++ \
    cairo-devel \
    maven && \
    yum clean all && \
    rm -rf /var/cache/yum \
    /var/tmp/* \
    /tmp/* \
    /var/log/*

# Verify SSL version
RUN python3 -c "import ssl; print(ssl.OPENSSL_VERSION)"

# Copy requirements files
COPY lambdas/execute_code/requirements/ /var/task/requirements/

# Install C libraries and Python packages
RUN xargs yum install -y < /var/task/requirements/c_requirements.txt && \
    yum clean all && \
    python3 -m pip install --no-cache-dir -r /var/task/requirements/python_requirements.txt && \
    pip3 install --no-cache-dir boto3==1.28.0 awslambdaric

# Set PYTHONPATH
ENV PYTHONPATH=/usr/local/lib/python3.12/site-packages:/usr/lib/python3.12/site-packages

# Set up Java dependencies
RUN mkdir -p /var/task/lib && \
    cd /var/task

# Copy pom.xml and download dependencies
COPY lambdas/execute_code/requirements/pom.xml /var/task/
RUN cd /var/task && \
    mvn dependency:copy-dependencies -DoutputDirectory=lib && \
    yum remove -y maven && \
    yum clean all

# Copy ALL files from execute_code directory
COPY lambdas/execute_code/ /var/task/
COPY layers/utils/python/ /var/task/utils/

WORKDIR /var/task

# Set entrypoint and command
ENTRYPOINT [ "/usr/bin/python3", "-m", "awslambdaric" ]
CMD [ "app.lambda_handler" ]