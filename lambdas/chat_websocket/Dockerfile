FROM public.ecr.aws/lambda/python:3.12

# Copy layer contents
COPY layers/utils/ /opt/

# Copy lambda code
COPY lambdas/chat_websocket/ ${LAMBDA_TASK_ROOT}

RUN python -m ensurepip && pip install --upgrade pip

# Install the specified packages to /opt/python
RUN pip install -r ${LAMBDA_TASK_ROOT}/requirements.txt

RUN pip install setuptools

COPY layers/additional_dependencies/bin/ffmpeg /opt/bin/ffmpeg

# Set the handler
CMD ["app.lambda_handler"]
