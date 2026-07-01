#!/bin/bash

# Node hostnames
NODES=("192.168.20.162" "192.168.20.183" "192.168.20.152")

# Determine the Swarm manager IP dynamically
SWARM_MANAGER_IP=""
MY_IPS=$(hostname -I)

for IP in $MY_IPS; do
    if [[ $IP == 192.168.10.* || $IP == 192.168.20.* ]]; then
        SWARM_MANAGER_IP="$IP:2377"
        break
    fi
done

if [[ -z $SWARM_MANAGER_IP ]]; then
    echo "Not connected to a recognized network (192.168.10.x or 192.168.20.x)."
    exit 1
fi

echo "Swarm manager IP set to $SWARM_MANAGER_IP"

# Ensure all nodes leave any existing Swarm
echo "Ensuring all nodes leave any existing Swarm..."
for NODE in "${NODES[@]}"; do
    echo "Checking if $NODE is online..."
    
    # Resolve hostname to IP and ping
    if ping -c 1 -W 2 "$NODE" > /dev/null 2>&1; then
        echo "$NODE is online. Connecting to leave Swarm..."
        ssh user@$NODE "docker swarm leave --force || echo 'Node $NODE is not part of a Swarm, skipping.'"
    else
        echo "$NODE is offline. Skipping."
    fi
done

# Ensure this machine also leaves any existing Swarm
echo "Leaving Swarm on the current machine..."
docker swarm leave --force || echo "Current machine is not part of a Swarm, skipping."

# Initialize manager if not already part of a Swarm
if ! docker info 2>/dev/null | grep -q "Swarm: active"; then
    echo "Initializing Swarm manager on $SWARM_MANAGER_IP..."
    docker swarm init --advertise-addr "${SWARM_MANAGER_IP%:2377}" || {
        echo "Failed to initialize Swarm manager."
        exit 1
    }
fi

# Get the Swarm join token for worker nodes
SWARM_TOKEN=$(docker swarm join-token -q worker)
if [[ -z $SWARM_TOKEN ]]; then
    echo "Failed to retrieve Swarm token."
    exit 1
fi

echo "Swarm token retrieved: $SWARM_TOKEN"

# Get this machine's hostname
MY_HOSTNAME=$(hostname)

# Loop through the nodes and connect them to the swarm
echo "Adding nodes to the Swarm..."
for NODE in "${NODES[@]}"; do
    echo "Checking if $NODE is online..."
    
    if ping -c 1 -W 2 "$NODE" > /dev/null 2>&1; then
        echo "$NODE is online. Connecting to add to Swarm..."
        if [[ $NODE == $MY_HOSTNAME ]]; then
            echo "Skipping self ($NODE) as Swarm node."
            continue
        fi
        ssh user@$NODE "docker swarm join --token $SWARM_TOKEN $SWARM_MANAGER_IP"
    else
        echo "$NODE is offline. Skipping."
    fi
done

echo "Swarm setup complete!"
