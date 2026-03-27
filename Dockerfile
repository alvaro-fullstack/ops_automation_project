FROM python:3.11-slim

# Install system dependencies including Ansible and PostgreSQL clients
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    sshpass \
    ansible \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Upgrade pip and install python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy application and ansible playbooks
COPY . /app

# Set environment variable to locate ansible folder
ENV ANSIBLE_DIR=/app/ansible

# Expose API port
EXPOSE 8000

# Run uvicorn server
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
