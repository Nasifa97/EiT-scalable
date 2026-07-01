#!/bin/bash
SWARM_TOKEN="SWMTKN-1-3j8ja04svscz6rdlxg2yg4kov4wemv3ayse936glq1yheuhbkt-8z31wrydfacp1crlxm95eg2a9"
SWARM_MANAGER_IP="192.168.10.157:2377"
NODES=("192.168.10.163" "192.168.10.184" "192.168.10.155" )

for NODE in "${NODES[@]}"; do
    echo "Connecting to $NODE..."
    ssh user@$NODE "docker swarm leave --force"
    ssh user@$NODE "docker swarm join --token $SWARM_TOKEN $SWARM_MANAGER_IP"
done