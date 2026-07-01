#!/bin/bash

# Ensure the user provides an input for the maximum value of X
if [ "$#" -ne 1 ]; then
  echo "Usage: $0 <max_X>"
  exit 1
fi

# Maximum value for X
MAX_X=$1

runloop() {
  # Loop from 1 to MAX_X
  for X in $(seq 1 "$MAX_X"); do
    echo "Running: bash ../../scripts/run_multiple_and_log_external.sh client_only1_img.py $X"
    
    # Execute the command
    bash ../../scripts/run_multiple_and_log_external.sh client_only1_img.py "$X"

    # Sleep for 5 seconds between executions
    sleep 5
  done
}

change_no_of_workers() {
  local no_of_workers=$1
  echo "Changing number of workers to $no_of_workers..."
  ssh lars@192.168.20.165 "docker service scale grpc-ai-server_grpc-server=$no_of_workers"
  sleep 5
  echo "Running with 20 iterations after worker change..."
  bash ../../scripts/run_multiple_and_log_external.sh client_only1_img.py "20"
  rm -rf ./results/2024*
}

move_results() {
  local test_no_of_workers=$1
  echo "Moving all results into a log folder for $test_no_of_workers workers..."
  pwd
  mkdir -p results/log"$test_no_of_workers"
  mv ./results/2024* ./results/log"$test_no_of_workers"
}

# Change number of workers and execute the tasks
change_no_of_workers 3
runloop
move_results 3

change_no_of_workers 6
runloop
move_results 6

change_no_of_workers 9
runloop
move_results 9

change_no_of_workers 12
runloop
move_results 12


change_no_of_workers 3

echo "All commands executed successfully."
