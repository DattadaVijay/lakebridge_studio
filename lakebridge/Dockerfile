FROM --platform=linux/amd64 python:3.12-slim

RUN apt-get update && apt-get install -y \
    curl \
    openjdk-21-jre-headless \
    unzip \
    procps \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL https://raw.githubusercontent.com/databricks/setup-cli/main/install.sh | sh

RUN pip install \
    fastapi \
    uvicorn \
    python-multipart \
    databricks-labs-lakebridge \
    databricks-bb-plugin

RUN curl -L "https://repo1.maven.org/maven2/com/databricks/labs/databricks-morph-plugin/0.6.17/databricks-morph-plugin-0.6.17.jar" \
    -o /opt/morpheus.jar

ARG DATABRICKS_HOST
ARG DATABRICKS_TOKEN

RUN printf "[DEFAULT]\nhost = %s\ntoken = %s\n[__settings__]\ndefault_profile = DEFAULT\n" \
    "$DATABRICKS_HOST" "$DATABRICKS_TOKEN" > /root/.databrickscfg

RUN databricks labs install lakebridge || true && \
    find /root/.databricks -name "config.py" 2>/dev/null | \
    xargs grep -l "more than one authorization" 2>/dev/null | \
    xargs -I{} sed -i 's/raise ValueError(f"validate: more than one authorization method configured: {names}")/pass  # patched/g' {} || true && \
    databricks labs install lakebridge

RUN databricks labs lakebridge install-transpile --include-llm-transpiler true || true

WORKDIR /workspace
COPY api.py /workspace/api.py

CMD ["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8000"]