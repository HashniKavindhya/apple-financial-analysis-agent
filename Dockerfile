
FROM python:3.12-slim

# Application directory inside the container
WORKDIR /app

# Python and application settings
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    HF_HOME=/app/model_cache

# Install required system libraries
RUN apt-get -o Acquire::Retries=5 \
    -o Acquire::http::Timeout=120 \
    -o Acquire::https::Timeout=120 \
    -o APT::Update::Error-Mode=any update && \
    apt-get -o Acquire::Retries=5 \
    -o Acquire::http::Timeout=120 \
    -o Acquire::https::Timeout=120 \
    install -y --no-install-recommends libgomp1 && \
    rm -rf /var/lib/apt/lists/*

# Install CPU-only PyTorch
RUN python -m pip install --timeout 300 \
    torch --index-url https://download.pytorch.org/whl/cpu

# Install Python dependencies
COPY requirements.txt .

RUN python -m pip install --timeout 300 \
    -r requirements.txt

# Copy application source code
COPY financial_agent/ financial_agent/
COPY app.py main.py ./
COPY tests/ tests/

# Create runtime directories
RUN mkdir -p data reports vector_store model_cache

# Streamlit port
EXPOSE 8501

# Start the web application
CMD ["python", "-m", "streamlit", "run", "app.py", "--server.address=0.0.0.0", "--server.port=8501"]
