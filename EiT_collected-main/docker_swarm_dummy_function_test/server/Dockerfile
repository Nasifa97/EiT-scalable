# Use the official Python image
FROM python:3.9-slim

# Set the working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Copy the gRPC files and server code
COPY . .

# Install dependencies
RUN pip install -r requirements.txt

# Expose the gRPC server port
EXPOSE 50051

# Run the gRPC server
CMD ["python", "server.py"]