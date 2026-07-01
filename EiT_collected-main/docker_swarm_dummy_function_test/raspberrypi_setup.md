# Setup of raspberry pi

## Do NOT install the apt version of the rpi-imager, user the website .deb file download

## The raspberry pi Uses NetworkManager to network settings, the chatbot often thinkgs it uses dhcpcd

## Operating system

On PC install rpi-imager

download from [website](https://www.raspberrypi.com/software/)

```bash
sudo apt intall imager_x.x.x_amd64.deb

```

Open the application and overwrite the sd card with `RASPBERRY PI OS (64-BIT)

Start the raspberry pi and go through the installation process, wifi setup and updates.

Turn on ssh in `Raspberry pi configuration - interfaces`

## Static IP

First figure out what network manager is running

On the newest version of raspberry pi os, i have `NetworkManager` runningm which can be seen by the running process.

```bash
systemctl status NetworkManager
```

The command line tool for interacting with the NetworkManager is `nmcli`.

First find the name of the connection using

```bash
nmcli connection show
```

Setting static ipv4 address, replace "Your_ConnectionName" with the name from the above connection shown.

```bash
sudo nmcli connection modify "Your_Connection_Name" ipv4.addresses 192.168.8.100/24 ipv4.gateway 192.168.8.1 ipv4.dns "8.8.8.8,8.8.4.4" ipv4.method manual
```

Bring up the connection, again replace "Your_connection_name" with the name of the internet.

```bash
sudo nmcli connection up "Your_Connection_Name"
```

**Note**: Rememer to set the computers on the same subnet, which can be checked by

```bash
ifconfig
```

**Note**: I either forgot to save, or else one has to change the ssh settings again to be able to make the ssh connection.

```bash
ssh user@192.168.8.100
```

## Install docker

I am unsure if the raspberry pi image comes with the needed firewall packages for running docker: [installation guide](https://docs.docker.com/engine/install/ubuntu/), where it says that docker is only compatible with `iptables-nft` and `iptables-legacy` **NOT** `nft`.

When I run

```bash
nft --version
```

I get

```bash
nftables v1.0.6 (Lester Gooch #5)
```

When I run

```bash
sudo iptables --version
```

I get

```bash
sudo: iptables: command not found
```

I will try the installation without changing stuff

[Docker documentation](https://docs.docker.com/engine/install/debian/)"

```bash
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
```

## setup Pi with headless

Using the raspberry pi imager, click the gear icon for advanced settings and set:

- Enable ssh
- Username
- Password
- Wireless LAN
- Time zone
- Keyboard layout

**Note**: Did not get it to work, since the pi did not automatically connect to the wifi?????

The idea was to scan the network before and after the boot of the pi

```bash
arp -a
```

or

```bash
nmap -sP 192.168.8.0/24
```

and ssh into the new connection that must be the pi, to then set the static ip.

## Retry of headless pi setup

When editing the network configurations with `nmcli` one edits the file in `/etc/NetworkManager/system-connections/<network-name>.mnconnection`, which have the following content in my case.

```bash
sudo cat /etc/NetworkManager/system-connections/H158-381_9B93.nmconnection
```

```nmconnection
[connection]
id=H158-381_9B93
uuid=c63a41c7-1b85-4401-848d-186e3a5f9209
type=wifi
interface-name=wlan0
timestamp=1732970126

[wifi]
mode=infrastructure
ssid=H158-381_9B93

[wifi-security]
key-mgmt=wpa-psk
psk=2tB3M7GaeLH

[ipv4]
address1=192.168.8.100/24,192.168.8.1
dns=8.8.8.8;
method=manual

[ipv6]
addr-gen-mode=stable-privacy
method=auto

[proxy]
```

`192.168.8.100/24` is the static address with mask 24

`192.168.8.1` is the gateway for internet access

`psk=2tB3M7GaeLH` is the password

`id=H158-381_9B93` and the filename is the name of the network

`dns=8.8.8.8;` the domain name server

`method=manual` For manual set static ip address instead of dynamic

Auto connect is by deafult on, else `autoconnect=false` should be specified under `[connection]`

### boot partition file to enable wifi from first boot

make file `/bootfs/wpa_supplicant.conf` and copy code

```conf
country=DK
ctrl_interface=DIR=/var/run/wpa_supplicant GROUP=netdev
update_config=1

network={
    ssid="H158-381_9B93"
    psk="2tB3M7GaeLH"
    key_mgmt=WPA-PSK
}
```

Add this file after going through writing the sd cart.

The Pi will update before it launches, hence it will take some time to start the first time.

- **STILL DOES NOT WORK, IT DOES NOT AUTOMATICALLY CONNECT STILL**

## This works

- Install the imager from the website not apt
- set the ssh and network settings in the installer before writing to the sd card
- Find the raspberry pi using the nmap command `nmap -sP 192.168.8.0/24`
- ssh into the raspberry pi `ssh user@<ip-of-pi>`, remember to detele earlier ssh keys `ssh-keygen -f "/home/jonas/.ssh/known_hosts" -R "<ip of pi>"`
- update the `/etc/NetworkManager/system-connections/preconfigured` file in the rootfs partition on the sd card
- Overwrite the `[ipv4]` settings
