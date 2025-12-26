# Use the official image which has Pandoc + TeXLive pre-installed
# This image is based on Alpine Linux (very lightweight)
FROM pandoc/latex:latest

# Install Python3 and Pip using Alpine's package manager
# We also create a virtual environment to avoid PEP 668 errors
RUN apk add --no-cache python3 py3-pip && \
    python3 -m venv /venv

# Add virtual environment to PATH
ENV PATH="/venv/bin:$PATH"

# Set working directory
WORKDIR /app

# Copy requirements and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of the app code
COPY . .

# We need to override the default entrypoint of the pandoc image
# (which usually defaults to running 'pandoc' directly)
ENTRYPOINT []

# Run the web server using Gunicorn for production stability
CMD ["gunicorn", "--bind", "0.0.0.0:10000", "app:app"]
