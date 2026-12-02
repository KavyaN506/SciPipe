# ==========================================
# SciPipe production image
# ==========================================
FROM python:3.12-slim AS production

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Install SciPipe runtime dependencies
COPY pyproject.toml .
COPY src/ src/

RUN pip install --no-cache-dir .

# Copy project configuration and sample data
COPY configs/ configs/
COPY data/ data/
COPY scripts/ scripts/
COPY alembic.ini .
COPY migrations/ migrations/
# Create artifact directories
RUN mkdir -p reports logs data/processed

CMD ["python", "-m", "scipipe.cli"]


# ==========================================
# SciPipe automated testing image
# ==========================================
FROM production AS test

# Install development dependencies
RUN pip install --no-cache-dir ".[dev]"

# Include automated tests
COPY tests/ tests/

# Run the automated test suite
CMD ["python", "-m", "pytest", "tests/", "-v"]
