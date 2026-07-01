#!/bin/bash

# Base folder for results
BASE_FOLDER="results"

# Create timestamped folder
TIMESTAMP=$(date +"%Y-%m-%d_%H-%M-%S")
RESULTS_FOLDER="$BASE_FOLDER/$TIMESTAMP"

# Create the folder structure
mkdir -p "$RESULTS_FOLDER"

# Define output files
CPU_LOG="$RESULTS_FOLDER/cpu_usage.log"
MEMORY_LOG="$RESULTS_FOLDER/memory_usage.log"

# Create or clear the log files
> "$CPU_LOG"
> "$MEMORY_LOG"

# Function to log CPU usage
log_cpu_usage() {
    # Get the current timestamp
    local timestamp=$(date +%s)

    # Extract and calculate CPU usage for each core
    local cpu_usage=$(mpstat -P ALL 1 1 | awk '{print $13}' | awk '/^[0-9]+(\.[0-9]+)?$/' | sed '1d' | awk '{printf "%.2f\t", 100.0 - $1}')

    # Get the number of detected CPUs
    local cpu_count=$(echo "$cpu_usage" | wc -w)

    # Add the timestamp to the end of the line
    local log_line="${cpu_usage}${timestamp}"

    # Check if the log file has a header
    if ! grep -q "CPU0" "$CPU_LOG"; then
        # Dynamically create the header based on the number of CPUs
        local header=""
        for ((i=0; i<cpu_count; i++)); do
            header+="CPU${i}\t"
        done
        header+="Timestamp"
        echo -e "$header" > "$CPU_LOG"
    fi

    # Append the log line to the log file
    echo -e "$log_line" >> "$CPU_LOG"
}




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

# Infinite loop to log usage every second
while true; do
    start_time=$(date +%s)
    log_cpu_usage
    log_memory_usage
    end_time=$(date +%s)
    elapsed=$((end_time - start_time))
    sleep_time=$((1 - elapsed))
    [ $sleep_time -gt 0 ] && sleep $sleep_time
done
