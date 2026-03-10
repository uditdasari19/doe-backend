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

# Stage 2: Build Coq
FROM amazonlinux:2 as coq-builder

# Install build dependencies
RUN yum update -y && \
    yum groupinstall -y "Development Tools" && \
    amazon-linux-extras install -y epel && \
    yum install -y \
    git \
    wget \
    tar \
    gzip \
    ocaml \
    ocaml-camlp5-devel \
    m4 \
    bubblewrap \
    gmp \
    gmp-devel \
    perl \
    which \
    findutils && \
    yum clean all

# Install OPAM
RUN wget https://github.com/ocaml/opam/releases/download/2.1.5/opam-2.1.5-x86_64-linux && \
    mv opam-2.1.5-x86_64-linux /usr/local/bin/opam && \
    chmod +x /usr/local/bin/opam

# Create installation directory
RUN mkdir -p /coq-install

WORKDIR /build

# Initialize OPAM as root (with disable-sandboxing)
RUN opam init --disable-sandboxing -y && \
    eval $(opam env) && \
    opam switch create 4.14.1 && \
    eval $(opam env)

# Install Coq
RUN eval $(opam env) && \
    opam update && \
    opam install -y coq.8.16.0 && \
    opam clean -a

# Copy installed files to /coq-install
RUN mkdir -p /coq-install/bin /coq-install/lib /coq-install/etc && \
    eval $(opam env) && \
    cp -r $(opam config var prefix)/bin/* /coq-install/bin/ && \
    cp -r $(opam config var prefix)/lib/* /coq-install/lib/ && \
    # Copy OPAM configuration
    cp -r /root/.opam/4.14.1 /coq-install/etc/opam-4.14.1 && \
    # Create findlib.conf if it doesn't exist
    mkdir -p /coq-install/etc/opam-4.14.1/lib && \
    touch /coq-install/etc/opam-4.14.1/lib/findlib.conf && \
    # Verify installation
    ls -la /coq-install/bin/coqc && \
    echo "Checking Coq installation locations:" && \
    find /coq-install -name coqc

# Stage 3: Final image
FROM amazonlinux:2

# Copy Python from python-builder
COPY --from=python-builder /usr/local/openssl /usr/local/openssl
COPY --from=python-builder /usr/local /usr/local

# Copy Coq from coq-builder
COPY --from=coq-builder /coq-install/bin /usr/local/bin
COPY --from=coq-builder /coq-install/lib /usr/local/lib
COPY --from=coq-builder /coq-install/etc/opam-4.14.1 /root/.opam/4.14.1

# Set up environment variables
ENV PATH="/usr/local/bin:${PATH}"
ENV LD_LIBRARY_PATH=/usr/local/openssl/lib:$LD_LIBRARY_PATH
ENV LDFLAGS="-L/usr/local/openssl/lib -Wl,-rpath,/usr/local/openssl/lib"

# Add Coq specific environment variables
ENV COQLIB="/usr/local/lib/coq"
ENV COQPATH="/usr/local/lib/coq"
ENV OCAMLPATH="/usr/local/lib/ocaml"
ENV CAML_LD_LIBRARY_PATH="/usr/local/lib/ocaml/stublibs:/usr/local/lib/ocaml"
ENV OCAMLFIND_CONF="/root/.opam/4.14.1/lib/findlib.conf"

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
    python3-devel \
    gmp \
    gmp-devel \
    findutils && \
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
COPY lambdas/execute_coq/ /var/task/
COPY layers/utils/python/ /var/task/utils/

WORKDIR /var/task

# Set entrypoint and command
ENTRYPOINT [ "/usr/bin/python3", "-m", "awslambdaric" ]
CMD [ "app.lambda_handler" ]

# Add verification steps for Coq in final stage
RUN coqc --version && \
    ls -la /usr/local/bin/coqc && \
    ls -la /usr/local/lib/coq && \
    echo "OCAMLFIND_CONF exists:" && \
    ls -la $OCAMLFIND_CONF || echo "OCAMLFIND_CONF not found at $OCAMLFIND_CONF" && \
    echo "Coq library exists:" && \
    ls -la $COQLIB || echo "COQLIB not found at $COQLIB"