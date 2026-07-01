#!/bin/bash

USER="user"

# Path to the script to deploy
LOCAL_SCRIPT="log_cpu_mem.sh"

#get date for result folder
TIMESTAMP=$(date +"%Y-%m-%d_%H:%M:%S")

# Remote paths
REMOTE_SCRIPT_FOLDER="/home/user/"
REMOTE_SCRIPT="log_cpu_mem.sh"
REMOTE_RESULTS_FOLDER="/home/user/results/"


# Local folder to store results
LOCAL_RESULTS_FOLDER="./results/$TIMESTAMP/"


# Ensure the local results folder exists
mkdir -p "$LOCAL_RESULTS_FOLDER"

# Check if the script to deploy exists
if [[ ! -f "$LOCAL_SCRIPT" ]]; then
    echo "Script $LOCAL_SCRIPT not found!"
    exit 1
fi

IPs=""
IDs=""
HOSTNAMEs=""
# Read the list of Docker workers and deploy the script and get the IP
counter=0
while IFS= read -r line; do
    if [[ counter -ne 0 ]]; then
        #check if line has does not have Leader in it
        if [[ $line != *"Leader"* ]]; then
            # Extract the IP address
            id=$(echo "$line" | awk '{print $1}')
            ID="$id"
            IP=$(docker node inspect "$id" --format '{{ .Status.Addr }}')
            HOSTNAME=$(docker node inspect "$id" --format '{{ .Description.Hostname }}')

            IDs="$IDs $id"
            IPs="$IPs $IP"
            HOSTNAMEs="$HOSTNAMEs $HOSTNAME"
        fi
    fi
    ((counter++))

done < <(docker node ls)

# echo ips
echo "Deploying the script to the following IPs:"
echo $IPs

#simultaniusly deploy the script to all the nodes
for IP in $IPs; do
    # Create a folder to store the results
    ssh "$USER@$IP" "mkdir -p $REMOTE_RESULTS_FOLDER"
    ssh "$USER@$IP" "mkdir -p $REMOTE_SCRIPT_FOLDER"

    # Copy the script to the remote machine
    scp "$LOCAL_SCRIPT" "$USER@$IP:$REMOTE_SCRIPT_FOLDER$REMOTE_SCRIPT"

    #make it executable
    ssh "$USER@$IP" "chmod +x $REMOTE_SCRIPT_FOLDER$REMOTE_SCRIPT"
    
    # Start the script on the remote machine in the background at the same time
    ssh "$USER@$IP" "bash $REMOTE_SCRIPT" &
done

#wait for enter to collect the results

read -p "Press enter to collect the results..."

# Stop scripts and Collect the results from all nodes
counter=1
for IP in $IPs; do
    # Stop the script on the remote machine
    ssh "$USER@$IP" "pkill -f $REMOTE_SCRIPT"
    
    #get the newest results folder
    NEWEST_RESULTS_FOLDER=$(ssh "$USER@$IP" "ls -td $REMOTE_RESULTS_FOLDER*/ | head -n 1") 

    hostname=$(echo "$HOSTNAMEs" | awk -v c="$counter" '{print $c}')
    counter=$((counter+1))
    
    # mkdir the local folder
    mkdir -p "$LOCAL_RESULTS_FOLDER/$hostname"
    # Copy the results from the remote machine
    scp -r "$USER@$IP:$NEWEST_RESULTS_FOLDER" "$LOCAL_RESULTS_FOLDER$hostname"

    # Remove the results folder from the remote machine
    ssh "$USER@$IP" "rm -rf $REMOTE_RESULTS_FOLDER"

    # Remove the script from the remote machine
    ssh "$USER@$IP" "rm -f $REMOTE_SCRIPT_FOLDER$REMOTE_SCRIPT"

    # get the name of the results folder
    RESULTS_FOLDER_NAME=$(basename $NEWEST_RESULTS_FOLDER)
    #move the files one level up
    mv "$LOCAL_RESULTS_FOLDER$hostname/$RESULTS_FOLDER_NAME"/* "$LOCAL_RESULTS_FOLDER$hostname"
    #remove the empty folder
    rm -rf "$LOCAL_RESULTS_FOLDER$hostname/$RESULTS_FOLDER_NAME"

done

echo "Results collected in $LOCAL_RESULTS_FOLDER"




