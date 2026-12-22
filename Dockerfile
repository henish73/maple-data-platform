FROM python:3.12-slim
WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
RUN pip install --no-cache-dir -e ".[dbt,dash]"
COPY dbt ./dbt
COPY sample_data ./sample_data
COPY dashboard ./dashboard
# Build the warehouse from the committed public-data snapshot, so the app needs no network at run time.
RUN python -m maple_ingest.cli load-sample && python -m maple_ingest.cli quality \
 && cd dbt && dbt build --profiles-dir . --no-partial-parse
RUN useradd -m app && chown -R app /app/data
USER app
CMD streamlit run dashboard/app.py --server.port=${PORT:-8080} --server.address=0.0.0.0 --server.headless=true --browser.gatherUsageStats=false --client.toolbarMode=minimal
