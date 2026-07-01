# Use the official Python image
FROM python:3.9-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    libgl1-mesa-glx \
    libglib2.0-0 \
    && rm -rf /var/lib/apt/lists/*


# Copy requirements
COPY requirements.txt .

# Install dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Set the working directory
WORKDIR /app


# Copy the gRPC files and server code
COPY . .

# Create the directory for logs
RUN mkdir -p /home/user && chmod -R 777 /home/user

# Expose the gRPC server port
EXPOSE 50052

# Run the gRPC server
CMD ["python", "server.py"]