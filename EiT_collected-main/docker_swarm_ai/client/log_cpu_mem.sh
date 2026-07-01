#!/bin/bash

# Base folder for results
BASE_FOLDER="results"

# Create timestamped folder
TIMESTAMP=$(date +"%Y-%m-%d_%H-%M-%S")
RESULTS_FOLDER="$BASE_FOLDER/$TIMESTAMP"

# Create the folder structure
mkdir -p "$RESULTS_FOLDER"

# Define output files
MEMORY_LOG="$RESULTS_FOLDER/memory_usage.log"
DOCKER_LOG="$RESULTS_FOLDER/docker_stats.log"

# Create or clear the log files
> "$MEMORY_LOG"
> "$DOCKER_LOG"

# Function to log memory usage
log_memory_usage() {
    local epoch_time=$(date +%s)
    local mem_info=$(grep -E 'MemTotal|MemAvailable' /proc/meminfo)
    local total=$(echo "$mem_info" | awk '/MemTotal/ {print $2 / 1024}')
    local available=$(echo "$mem_info" | awk '/MemAvailable/ {print $2 / 1024}')
    local used=$(echo "$total - $available" | bc)

    # Append memory usage data
    echo -e "$total\t$used\t$available\t$epoch_time" >> "$MEMORY_LOG"

    # Add header only once
    if ! grep -q "Total" "$MEMORY_LOG"; then
        echo -e "Total\tUsed\tFree\tTimestamp" | cat - "$MEMORY_LOG" > temp && mv temp "$MEMORY_LOG"
    fi
}

# Function to log Docker stats
log_docker_stats() {
    local timestamp=$(date +%s)

    # Collect stats in the background
    docker stats --no-stream --format '{{.Name}}\t{{.CPUPerc}}' | {
        if [ ! -f "$DOCKER_LOG" ]; then
            local header="Timestamp"
            while read -r line; do
                local container=$(echo "$line" | awk '{print $1}')
                header+="\t${container}Cpu"
            done
            echo -e "$header" > "$DOCKER_LOG"
        fi

        local log_line="$timestamp"
        while read -r line; do
            local cpu=$(echo "$line" | awk '{print $2}' | sed 's/%//')
            log_line+="\t$cpu"
        done
        echo -e "$log_line" >> "$DOCKER_LOG"
    } &
}


# Infinite loop to log usage every second
while true; do
    start_time=$(date +%s)
    log_memory_usage
    log_docker_stats
    end_time=$(date +%s)
    elapsed=$((end_time - start_time))
    sleep_time=$((1 - elapsed))
    [ $sleep_time -gt 0 ] && sleep $sleep_time
    if [ $elapsed -gt 1 ]; then
        echo "Warning: Logging took longer than 1 second!"
    fi
done
