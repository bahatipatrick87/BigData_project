FROM python:3.9-slim

WORKDIR /app

# Install dependencies
RUN pip install kafka-python

# Copy script
COPY notification_service.py .

# Run
CMD ["python", "-u", "notification_service.py"]
