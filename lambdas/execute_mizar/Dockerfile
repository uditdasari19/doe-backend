FROM amazonlinux:2 as python-builder

RUN mkdir -p /var/cache/yum-large && \
    echo "cachedir=/var/cache/yum-large" >> /etc/yum.conf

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

RUN wget https://www.openssl.org/source/openssl-1.1.1w.tar.gz && \
    tar -xzvf openssl-1.1.1w.tar.gz && \
    cd openssl-1.1.1w && \
    ./config --prefix=/usr/local/openssl --openssldir=/usr/local/openssl && \
    make && \
    make install && \
    cd .. && \
    rm -rf openssl-1.1.1w*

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

FROM amazonlinux:2

COPY --from=python-builder /usr/local/openssl /usr/local/openssl
COPY --from=python-builder /usr/local /usr/local

RUN ln -sf /usr/local/bin/python3.12 /usr/bin/python3 && \
    ln -sf /usr/local/bin/pip3.12 /usr/bin/pip3

ENV LD_LIBRARY_PATH=/usr/local/openssl/lib:$LD_LIBRARY_PATH
ENV LDFLAGS="-L/usr/local/openssl/lib -Wl,-rpath,/usr/local/openssl/lib"

RUN yum update -y && \
    yum install -y \
    gcc \
    gcc-c++ \
    wget \
    tar && \
    yum clean all

RUN wget https://mizar.uwb.edu.pl/~softadm/current/mizar-8.1.11_5.68.1412-i386-linux.tar && \
    tar -xvf mizar-8.1.11_5.68.1412-i386-linux.tar -C /usr/local && \
    ln -sf /usr/local/mizar/bin/* /usr/local/bin/ && \
    rm mizar-8.1.11_5.68.1412-i386-linux.tar

ENV MIZFILES=/usr/local/share/mizar

RUN pip3 install --no-cache-dir awslambdaric

COPY lambdas/execute_mizar/ /var/task/

WORKDIR /var/task

ENTRYPOINT [ "/usr/bin/python3", "-m", "awslambdaric" ]
CMD [ "app.lambda_handler" ]
