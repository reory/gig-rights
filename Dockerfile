FROM python:3.14-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY pyproject.toml README.md ./
COPY gig_rights ./gig_rights
COPY tests ./tests
COPY data ./data
# Install runtime package plus the explicitly declared dev dependency group.
RUN python -m pip install --no-cache-dir -e . pytest pytest-cov hypothesis ruff httpx httpx2
EXPOSE 8000
CMD ["uvicorn", "gig_rights.main:app", "--host", "0.0.0.0", "--port", "8000"]