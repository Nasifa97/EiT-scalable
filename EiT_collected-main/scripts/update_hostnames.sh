#!/bin/bash

# Define the Raspberry Pi details
declare -A pis=(
    ["192.168.10.10"]="BluePi"
    ["192.168.10.163"]="GreyCase"
    ["192.168.10.184"]="MetalCase1"
    ["192.168.10.155"]="MetalCase2"
    ["192.168.10.167"]="CameraPi"
    ["192.168.20.10"]="BluePiEth"
    ["192.168.20.162"]="GreyCaseEth"
    ["192.168.20.183"]="MetalCase1Eth"
    ["192.168.20.152"]="MetalCase2Eth"
    ["192.168.20.166"]="CameraPiEth"
)

# Define username
username="user"

# Loop through each Raspberry Pi
for ip in "${!pis[@]}"; do
    hostname=${pis[$ip]}
    echo "Checking connectivity to $ip ($hostname)..."
    
    # Check if the Raspberry Pi is reachable
    if ping -c 1 -W 2 "$ip" > /dev/null 2>&1; then
        echo "$ip is reachable. Updating hostname to $hostname..."
        
        # Connect to the Raspberry Pi and update the hostname
        ssh -o ConnectTimeout=5 "${username}@${ip}" << EOF
            echo "$hostname" | sudo tee /etc/hostname
            sudo sed -i "s/127.0.1.1.*/127.0.1.1 $hostname/" /etc/hosts
            echo "Hostname changed to $hostname"
            sudo reboot
EOF
    else
        echo "Failed to reach $ip ($hostname). Skipping."
    fi
done

echo "Hostname update complete. The reachable Raspberry Pis are rebooting."
