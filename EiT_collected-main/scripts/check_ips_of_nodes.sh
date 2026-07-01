#!/bin/bash

# Print the header
counter=0
# Get the list of nodes with all details
while IFS= read -r line; do
    if [[ $counter -eq 0 ]]; then
        echo -e "$line\tIP Address"
    else
        
        # Get the IP address of the node
        id=$(echo "$line" | awk '{print $1}')
        ip=$(docker node inspect "$id" --format '{{ .Status.Addr }}')
        # Print the hostname and IP address
        echo -e "$line\t\t$ip"
    fi
    ((counter++))

done < <(docker node ls)
