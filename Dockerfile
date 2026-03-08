FROM python:3.11-slim

# Step 10: Docker & Deployment Configuration
# Using a slim Python image reduces attack surface and image size.

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV PYTHONPATH=/code

# Set work directory
WORKDIR /code

# Install system dependencies required for building C++ extensions (like FAISS / Numpy)
RUN apt-get update \
    && apt-get install -y --no-install-recommends gcc build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt /code/
RUN pip install --no-cache-dir --upgrade pip
RUN pip install --no-cache-dir -r requirements.txt

# Copy the actual project source
COPY ./app /code/app
COPY ./rag /code/rag
# Ensure local data directory is available for memory / DB
RUN mkdir -p /code/data

# Expose the API port
EXPOSE 8000

# Command to run the FastApi application via Uvicorn workers
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--workers", "4"]
