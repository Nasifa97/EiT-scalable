FROM jonasskovbakke/grpc-ai-server-base:latest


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