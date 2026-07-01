#!/bin/bash

# Define the associative array of Raspberry Pis
declare -A pis=(
    ["192.168.10.163"]="GreyCase"
    ["192.168.10.184"]="MetalCase1"
    ["192.168.10.155"]="MetalCase2"
    ["192.168.10.167"]="CameraPi"
)

# Command to disable Wi-Fi
disable_wifi_command="sudo ip link set wlan0 down"

# Iterate through each Raspberry Pi
for ip in "${!pis[@]}"; do
    hostname=${pis[$ip]}
    echo "Connecting to $hostname ($ip)..."
    
    # Use SSH to disable Wi-Fi
    ssh user@$ip "$disable_wifi_command"
    
    if [ $? -eq 0 ]; then
        echo "Wi-Fi disabled on $hostname ($ip)."
    else
        echo "Failed to disable Wi-Fi on $hostname ($ip)."
    fi
done