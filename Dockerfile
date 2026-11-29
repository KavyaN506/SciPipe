FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install the SciPipe Python package
COPY pyproject.toml .
COPY src/ src/

RUN pip install --no-cache-dir .

# Copy pipeline configuration and sample data
COPY configs/ configs/
COPY data/ data/
COPY scripts/ scripts/

# Create directories for generated artifacts
RUN mkdir -p reports logs data/processed

CMD ["python", "-m", "scipipe.cli"]
