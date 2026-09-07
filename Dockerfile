# Use of official Linux-image (Python)
FROM python:3.11-slim

# Put working directory in the container
WORKDIR /app

# Copy the list of dependencies and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy rest of the application code (app.py)
COPY app.py .

 # Make directory for SQLite database
RUN mkdir data

# Expose the port FastAPI will run on
EXPOSE 8000

# Start the web server when the container starts
CMD ["uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]