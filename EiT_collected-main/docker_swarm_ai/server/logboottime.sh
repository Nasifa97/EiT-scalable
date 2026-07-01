#!/bin/bash

# Usage: ./scale_log.sh <iterations>
# Example: ./scale_log.sh 5

# Configuration
SERVICE_NAME="grpc-ai-server_grpc-server"
LOG_BOOT="boottime.log"

ITERATIONS=${1:-1}  # Default to 1 iteration if not provided
NUMBEROFSCALING=3

# Initialize log files with headers
echo "Iteration,Replica_ID,Start_Time,End_Time,Elapsed_Seconds" > "$LOG_BOOT"


# Function to get current running container IDs for the service
get_current_containers() {
    docker service ps $SERVICE_NAME --format "{{.ID}}" | sort
}

# Start the iterations
for ((i=1; i<=ITERATIONS; i++))
do
    echo "------------------------------"
    echo "Iteration $i: Scaling Up by $NUMBEROFSCALING replicas."

    # Get current container IDs before scaling up
    containers_before=$(get_current_containers)
    #echo "containers before: $containers_before"

    # Get current number of replicas
    current_replicas=$(docker service inspect --format='{{.Spec.Mode.Replicated.Replicas}}' "$SERVICE_NAME")
    new_replicas=$((current_replicas + NUMBEROFSCALING))

    # Scale up the service
    docker service scale "$SERVICE_NAME"="$new_replicas"
    echo "Scaled service to $new_replicas replicas."

    # Wait until the service reaches the desired replica count
    echo "Waiting for service to scale up..."
    while true; do
        current=$(docker service inspect --format='{{.Spec.Mode.Replicated.Replicas}}' "$SERVICE_NAME")
        if [ "$current" -ge "$new_replicas" ]; then
            break
        fi
        sleep 1
    done

    # Allow some time for containers to start
    sleep 2

    # Get container IDs after scaling up
    containers_after=$(get_current_containers)

    # Identify new containers by comparing before and after
    new_containers=$(comm -13 <(echo "$containers_before" | sort) <(echo "$containers_after" | sort))

    echo "New containers identified: $new_containers"

    # Log boot times for new containers
    for container_id in $new_containers
    do  

        # Get container start time
        start_time=$(docker inspect --format='{{.CreatedAt}}' "$container_id")
        
        # Wait until the container is healthy or running
        health_status=$(docker inspect --format='{{.Status.State}}' "$container_id")

        if [ "$health_status" != "running" ] && [ "$health_status" != "none" ]; then
            echo "Waiting for container $container_id to become healthy..."
            while true; do
                health_status=$(docker inspect --format='{{.Status.State}}' "$container_id")
                if [ "$health_status" == "running" ]; then
                    break
                fi
                sleep 1
            done
        fi

        # Record end time
        end_time=$(docker inspect --format='{{.Status.Timestamp}}' "$container_id")
        
        # Calculate elapsed time in seconds
        start_rfc3339=$(echo "$start_time" | sed 's/ +0000 UTC$//; s/ /T/;')Z
        end_rfc3339=$(echo "$end_time" | sed 's/ +0000 UTC$//; s/ /T/;')Z
        
        echo "Start time start_rfc3339 $container_id: $start_rfc3339"
        echo "End time end_rfc3339 $container_id: $end_rfc3339"

        # Now that they are in a parseable format, date should work:
        start_epoch=$(date -u -d "$start_rfc3339" +%s.%N)
        end_epoch=$(date -u -d "$end_rfc3339" +%s.%N)
        elapsed=$(awk -v s="$start_epoch" -v e="$end_epoch" 'BEGIN {print e - s}')


        # Log to boottime.log
        echo "$i,$container_id,$start_time,$end_time,$elapsed" >> "$LOG_BOOT"
        echo "Logged boot time for $replica_id: $elapsed seconds."
    done

    echo "Scaling Up complete. Boot times logged in $LOG_BOOT."

    # Proceed to Scaling Down by removing the 3 replicas just added
    echo "Iteration $i: Scaling Down by $NUMBEROFSCALING replicas."

    # Get container IDs before scaling down
    containers_before_down=$(get_current_containers)
    
    # Calculate new replica count after scaling down
    scaledown_replicas=$((new_replicas - NUMBEROFSCALING))

    # Scale down the service
    docker service scale "$SERVICE_NAME"="$scaledown_replicas"
    echo "Scaled service to $scaledown_replicas replicas."

    
done

echo "------------------------------"
echo "All $ITERATIONS iterations completed successfully."
echo "Boot times recorded in $LOG_BOOT."

