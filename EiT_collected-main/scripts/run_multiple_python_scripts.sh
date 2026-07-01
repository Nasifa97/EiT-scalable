#!/bin/bash

# Check if the required arguments are provided
if [ "$#" -ne 2 ]; then
  echo "Usage: $0 <python_script> <number_of_runs>"
  exit 1
fi

# Inputs
PYTHON_SCRIPT="$1"
NUM_RUNS="$2"

# Validate the Python script path
if [ ! -f "$PYTHON_SCRIPT" ]; then
  echo "Error: Python script $PYTHON_SCRIPT not found!"
  exit 1
fi

# Validate the number of runs
if ! [[ "$NUM_RUNS" =~ ^[0-9]+$ ]]; then
  echo "Error: Number of runs must be a positive integer."
  exit 1
fi

# Get the current timestamp
CURRENT_TIME=$(date +"%Y-%m-%d-%H:%M:%S")

# Start timer
start_time=$(date +%s)

# Run the Python script the specified number of times concurrently
for i in $(seq 1 "$NUM_RUNS"); do
  python3 "$PYTHON_SCRIPT" "$CURRENT_TIME" &
done

# Wait for all background processes to finish
wait

# End timer
end_time=$(date +%s)

# Calculate total execution time
total_time=$((end_time - start_time))

# Save and echo the total time
echo "Total time: $total_time seconds"
echo "Total time: $total_time seconds" >> results/$CURRENT_TIME/execution_time.log
