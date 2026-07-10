# Use an official, lightweight Python image
FROM python:3.12-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PORT=8080

# Set the working directory inside the container
WORKDIR /app

# Copy requirements file first
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the rest of your backend files
COPY . .

# Expose port 8080
EXPOSE 8080

# Start the web server
# NOTE: If your main Python file is named "main.py", keep "main:app". 
# If your file is named "app.py", change this to "app:app".
CMD exec gunicorn --bind :$PORT --workers 1 --threads 8 --timeout 0 main:app
