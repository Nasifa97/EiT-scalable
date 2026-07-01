#!/bin/bash

# Ensure the user provides an input for the maximum value of X
if [ "$#" -ne 1 ]; then
  echo "Usage: $0 <max_X>"
  exit 1
fi

# Maximum value for X
MAX_X=$1


echo "Running: bash ../../scripts/run_multiple_and_log_external.sh client_only1_img.py $MAX_X"

# Execute the command
bash ../../scripts/run_multiple_and_log_external.sh client_only1_img.py "$MAX_X"




echo "All commands executed successfully."
