#!/bin/bash

# Check if the required arguments are provided for the Python script execution
if [ "$#" -ne 2 ]; then
  echo "Usage: $0 <python_script> <number_of_runs>"
  exit 1
fi

# Inputs for Python script and number of runs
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

# Get the current timestamp for result folder
CURRENT_TIME=$(date +"%Y-%m-%d-%H:%M:%S")

# Start log collection (This will be run first, as required)
USER="user"

# Path to the script to deploy
LOCAL_SCRIPT="log_cpu_mem.sh"

# Remote paths
REMOTE_SCRIPT_FOLDER="/home/$USER/"
REMOTE_SCRIPT="log_cpu_mem.sh"
REMOTE_RESULTS_FOLDER="/home/$USER/results/"

# Local folder to store results
LOCAL_RESULTS_FOLDER="./results/$CURRENT_TIME/"

# Ensure the local results folder exists
mkdir -p "$LOCAL_RESULTS_FOLDER"

# Check if the script to deploy exists
if [[ ! -f "$LOCAL_SCRIPT" ]]; then
    echo "Script $LOCAL_SCRIPT not found!"
    exit 1
fi

# Read the list of Docker workers and deploy the script and get the IP
declare -a IPs
declare -a IDs
declare -a HOSTNAMEs

counter=0
while IFS= read -r line; do
    if [[ counter -ne 0 && $line != *"Leader"* ]]; then
        # Extract the ID and get corresponding IP and Hostname
        id=$(echo "$line" | awk '{print $1}')
        IP=$(docker node inspect "$id" --format '{{ .Status.Addr }}')
        HOSTNAME=$(docker node inspect "$id" --format '{{ .Description.Hostname }}')

        IDs+=("$id")
        IPs+=("$IP")
        HOSTNAMEs+=("$HOSTNAME")
    fi
    ((counter++))
done < <(docker node ls)

echo "Deploying the script to the following IPs:"
echo "${IPs[@]}"

# Deploy the script simultaneously to all nodes
deploy_script() {
    local ip="$1"

    # Ensure remote folders exist
    ssh "$USER@$ip" "mkdir -p $REMOTE_RESULTS_FOLDER $REMOTE_SCRIPT_FOLDER"

    # Copy the script to the remote machine
    scp "$LOCAL_SCRIPT" "$USER@$ip:$REMOTE_SCRIPT_FOLDER$REMOTE_SCRIPT"

    # Make it executable
    ssh "$USER@$ip" "chmod +x $REMOTE_SCRIPT_FOLDER$REMOTE_SCRIPT"
    
    # Start the script on the remote machine in the background
    ssh "$USER@$ip" "bash $REMOTE_SCRIPT_FOLDER$REMOTE_SCRIPT" &
}

for IP in "${IPs[@]}"; do
    deploy_script "$IP"
done

# Start timer for Python script execution
start_time=$(date +%s%N)

# Run the Python script the specified number of times concurrently
declare -a python_pids
for i in $(seq 1 "$NUM_RUNS"); do
  python3 "$PYTHON_SCRIPT" "$CURRENT_TIME" &
  python_pids+=("$!") # Save the PID of the Python process
done

# Wait only for the Python script processes
for pid in "${python_pids[@]}"; do
  wait "$pid"
done

# End timer for Python script execution
end_time=$(date +%s%N)

# Calculate the total execution time for the Python script
total_time=$((end_time - start_time))

# Save and echo the total time
echo "Total time for Python script execution: $total_time seconds"
echo "Total time for Python script execution: $total_time seconds" >> "results/$CURRENT_TIME/execution_time.log"



# Collect results and clean up
collect_results() {
    local ip="$1"
    local hostname="$2"

    # Stop the script on the remote machine
    ssh "$USER@$ip" "pkill -f $REMOTE_SCRIPT" || echo "Failed to stop script on $hostname"

    # Get the newest results folder
    NEWEST_RESULTS_FOLDER=$(ssh "$USER@$ip" "ls -td $REMOTE_RESULTS_FOLDER*/ | head -n 1") 

    # Create local folder for results
    mkdir -p "$LOCAL_RESULTS_FOLDER/$hostname"
    
    # Copy the results
    scp -r "$USER@$ip:$NEWEST_RESULTS_FOLDER" "$LOCAL_RESULTS_FOLDER/$hostname"

    # Clean up remote results and script
    ssh "$USER@$ip" "rm -rf $REMOTE_RESULTS_FOLDER $REMOTE_SCRIPT_FOLDER$REMOTE_SCRIPT"

    # Get the results folder name and move files
    RESULTS_FOLDER_NAME=$(basename "$NEWEST_RESULTS_FOLDER")
    mv "$LOCAL_RESULTS_FOLDER/$hostname/$RESULTS_FOLDER_NAME"/* "$LOCAL_RESULTS_FOLDER/$hostname"
    rm -rf "$LOCAL_RESULTS_FOLDER/$hostname/$RESULTS_FOLDER_NAME"
}

counter=0
for IP in "${IPs[@]}"; do
    collect_results "$IP" "${HOSTNAMEs[$counter]}"
    ((counter++))
done

echo "Results collected in $LOCAL_RESULTS_FOLDER"
