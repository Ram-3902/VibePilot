# Use an official, lightweight Python image
FROM python:3.12-slim

# Prevent Python from writing .pyc files and enable unbuffered logging
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Set the working directory inside the container
WORKDIR /app

# Copy the requirements file from your backend folder
COPY requirements.txt .

# Install FastAPI and Uvicorn dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your backend files
COPY . .

# Expose port 8080 (Google Cloud Run's default port)
EXPOSE 8080

# Start FastAPI using Uvicorn, binding dynamically to Google's PORT variable
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT}"]
