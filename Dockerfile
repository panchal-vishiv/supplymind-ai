FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HF_HOME=/app/.runtime/hf
RUN useradd -m -u 10001 app && mkdir .runtime && chown app .runtime
COPY pyproject.toml ./
COPY supplymind ./supplymind
COPY evaluations ./evaluations
ARG INSTALL_RAG=false
RUN if [ "$INSTALL_RAG" = true ]; then pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu && pip install --no-cache-dir '.[rag]'; else pip install --no-cache-dir .; fi
COPY data ./data
COPY frontend ./frontend
RUN chmod -R a+rX supplymind evaluations data frontend
USER app
EXPOSE 8000
HEALTHCHECK --start-period=45s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/mode',timeout=5)"
CMD ["python","-m","uvicorn","supplymind.preview:app","--host","0.0.0.0","--port","8000"]
