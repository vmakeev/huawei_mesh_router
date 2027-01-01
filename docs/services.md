# Services

The component provides access to some services that can be used in your automations or other use cases.

## Access lists

See also: [access control mode](controls.md#wi-fi-access-control-mode)

### Add device to the blacklist

Service name: `huawei_mesh_router.blacklist_add`

Example:
```
service: huawei_mesh_router.blacklist_add
data:
  mac_address: "11:22:33:44:55:66"
```

![Service call](images/service_blacklist_add.png)

Adds a device with the specified MAC address to the blacklist. If the device is on the whitelist, it will automatically be removed from it.

### Add device to the whitelist

Service name: `huawei_mesh_router.whitelist_add`

Example:
```
service: huawei_mesh_router.whitelist_add
data:
  mac_address: "11:22:33:44:55:66"
```

![Service call](images/service_whitelist_add.png)

Adds a device with the specified MAC address to the whitelist. If the device is on the blacklist, it will automatically be removed from it.

### Remove device from the blacklist

Service name: `huawei_mesh_router.blacklist_remove`

Example:
```
service: huawei_mesh_router.blacklist_remove
data:
  mac_address: "11:22:33:44:55:66"
```

![Service call](images/service_blacklist_remove.png)

Removes a device with the specified MAC address from the blacklist.

### Remove device from the whitelist

Service name: `huawei_mesh_router.whitelist_remove`

Example:
```
service: huawei_mesh_router.whitelist_remove
data:
  mac_address: "11:22:33:44:55:66"
```

![Service call](images/service_whitelist_remove.png)

Removes a device with the specified MAC address from the whitelist.

### Set up a guest network

Service name: `huawei_mesh_router.guest_network_setup`

Example:
```
service: huawei_mesh_router.guest_network_setup
data:
  serial_number: ABC123456789
  enabled: true
  ssid: MyGuestWiFi
  duration: four_hours
  security: encrypted
  password: K3k*eJWtFv!~ME4}

```

![Service call](images/service_guest_network_setup.png)

Configures the parameters of the guest Wi-Fi network.

The serial number of the router can be found in the web interface at this address: `http://<your-router-address>/html/index.html#/more/deviceinfo`

![Serial number](images/router_serial_number.png)

### Set DNS servers

Service name: `huawei_mesh_router.set_dns_servers`

Example:
```
service: huawei_mesh_router.set_dns_servers
data:
  serial_number: ABC123456789
  primary: 192.168.1.10
  secondary: 1.1.1.1
```

Sets the DNS servers that the router hands out over DHCP. The web interface does not show this setting. Only administrators can call this service.

* Omit `primary` and `secondary` to return to automatic.
* Omit `secondary` to use the primary server for both.
* The service fails if the router does not keep the new values.
* Devices get the new servers when they renew their DHCP lease or reconnect.
* With AdGuard Home or Pi-hole, devices may use the secondary server at any time, which bypasses filtering.

The current servers are shown by the [LAN DNS sensor](sensors.md#dns-servers).

_Note: Custom servers were tested by [others](https://github.com/NMNeto/huawei-ax3-dhcp-dns) on the AX3 (WS7200-20, firmware 11.0.5.x) with a script that sends the same request. Returning to automatic has not been tested on a router._