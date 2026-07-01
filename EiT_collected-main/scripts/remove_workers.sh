#!/bin/bash
# This script removes all worker nodes from the Docker Swarm manager

# Get the list of workers connected to the manager
WORKERS=$(docker node ls --filter role=worker --format '{{.Hostname}}')

if [ -z "$WORKERS" ]; then
    echo "No workers found in the swarm."
    exit 0
fi

# Loop through the workers and force them to leave the swarm
for WORKER in $WORKERS; do
    echo "Removing worker $WORKER..."
    docker node rm --force $WORKER
done

docker swarm leave --force

echo "All workers have been removed."
