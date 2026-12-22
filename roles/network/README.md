# Network

Configures interface renaming, IPv4/IPv6 and other configurations for base interfaces, VLANs, and `if_bridge(4)` bridges, default routes, static `resolv.conf(5)`, and TCP socket buffer tunables.

## Requirements

* A supported release of FreeBSD (see [supported releases](https://www.freebsd.org/security/#sup)).
* An already bootstrapped FreeBSD environment, i.e.:
  * With a Python runtime.
  * With key-based SSH access.
  * A functional `become` setup.

The last set of requirements can be easily met by running the [`ap_labs.freebsd_provisioning.bootstrap`](../bootstrap/README.md) role as a precursor to this one.

## Role Variables

<!-- BEGIN_ANSIBLE_DOCS -->
### Entrypoint: `main`

Network interfaces configuration, routing, and DNS resolution.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `network_max_socket_buffer_size` | `int` | no | `16777216` | Maximum socket buffer size in bytes for the `kern.ipc.maxsockbuf` `sysctl`(8). |
| `network_rtsold_enabled` | `bool` | no | `true` | Enable and start the IPv6 Router Solicitation daemon (`rtsold`(8)). |
| `network_remove_stock_configuration` | `bool` | no | `false` | Remove existing `ifconfig_*` lines from `/etc/rc.conf` not matched by `network_preserve_custom_configurations`. |
| `network_preserve_custom_configurations` | `str` | no | — | Regular expression fragment matching `ifconfig_*` entries in `/etc/rc.conf` that should be preserved when `network_remove_stock_configuration` is set to `true`. This fragment is first prepended with an `ifconfig_` clause anchored to the beginning of the string, and then negated with "negative lookahead" which causes the full regular expression to skip all matched lines, thus preserving them. This option is required when `network_remove_stock_configuration` is true. |
| `network_renamed_interfaces[]` | `list` of `dict` | no | `[]` | List of network interfaces to rename. |
| `network_renamed_interfaces[].src` | `str` | **yes** | — | Original interface name. |
| `network_renamed_interfaces[].dest` | `str` | **yes** | — | Desired interface name. |
| `network_base_interfaces[]` | `list` of `dict` | no | `[]` | List of physical or base network interfaces to configure. |
| `network_base_interfaces[].name` | `str` | **yes** | — | Interface name. |
| `network_base_interfaces[].mtu` | `int` | no | — | MTU for the interface. |
| `network_base_interfaces[].ipv4` | `str` | no | — | IPv4 address/CIDR or the `DHCP` or `SYNCDHCP` keywords. |
| `network_base_interfaces[].ipv6` | `str` | no | — | IPv6 address or space-separated `ifconfig`(8) compatible IPv6 keywords/configurations. |
| `network_base_interfaces[].opts` | `str` | no | — | Additional space-separated `ifconfig`(8) options. |
| `network_vlan_interfaces[]` | `list` of `dict` | no | `[]` | List of 802.1Q VLAN interfaces to create. |
| `network_vlan_interfaces[].parent` | `str` | **yes** | — | Parent interface name hosting a collection of VLANs. |
| `network_vlan_interfaces[].vlans[]` | `list` of `dict` | **yes** | — | List of VLAN definitions hosted by `network_vlan_interfaces[].parent`. |
| `network_vlan_interfaces[].vlans[].tag` | `int` | **yes** | — | 802.1Q VLAN tag ID. |
| `network_vlan_interfaces[].vlans[].mtu` | `int` | no | — | MTU for the interface. |
| `network_vlan_interfaces[].vlans[].ipv4` | `str` | no | — | IPv4 address/CIDR or the `DHCP` or `SYNCDHCP` keywords. |
| `network_vlan_interfaces[].vlans[].ipv6` | `str` | no | — | IPv6 address or space-separated `ifconfig`(8) compatible IPv6 keywords/configurations. |
| `network_vlan_interfaces[].vlans[].opts` | `str` | no | — | Additional space-separated `ifconfig`(8) options. |
| `network_bridge_interfaces[]` | `list` of `dict` | no | `[]` | List of `if_bridge`(4) cloned bridge interfaces to create. |
| `network_bridge_interfaces[].name` | `str` | **yes** | — | Bridge interface name. |
| `network_bridge_interfaces[].members` | `list` of `str` | **yes** | — | Ordered list of member interfaces of the bridge. The first such member is configured with STP protocol. |
| `network_bridge_interfaces[].mtu` | `int` | no | — | MTU for the interface. |
| `network_bridge_interfaces[].ipv4` | `str` | no | — | IPv4 address/CIDR or the `DHCP` or `SYNCDHCP` keywords. |
| `network_bridge_interfaces[].ipv6` | `str` | no | — | IPv6 address or space-separated `ifconfig`(8) compatible IPv6 keywords/configurations. |
| `network_bridge_interfaces[].opts` | `str` | no | — | Additional space-separated `ifconfig`(8) options. |
| `network_default_route_ipv4` | `str` | no | — | IPv4 default gateway address (removed from `/etc/rc.conf` when omitted). |
| `network_default_route_ipv6` | `str` | no | — | IPv6 default gateway address (removed from `/etc/rc.conf` when omitted). |
| `network_dns_resolver` | `dict` | no | — | Static DNS resolver configuration. |
| `network_dns_resolver.domain` | `str` | no | — | Local domain name. |
| `network_dns_resolver.search` | `str` | no | — | Space-separated search list for hostname lookups. |
| `network_dns_resolver.nameservers` | `list` of `str` | no | — | List of DNS nameserver IP addresses. |
| `network_dns_resolver.options` | `str` | no | — | Space-separated resolver options. |
| `network_bridge_filtering_enabled` | `bool` | no | `false` | Enable packet filtering on bridge interfaces and bridge members via the `net.link.bridge.pfil_bridge` & `net.link.bridge.pfil_member` `sysctl`(8)'s. |
| `network_bridge_filtering_disabled` | `bool` | no | — | Disable packet filtering on bridge interfaces and bridge members via `sysctl`(8). DEPRECATED: Replaced by `network_bridge_filtering_enabled` for clearer boolean semantics. |
| `network_send_buffer_size` | `int` | no | `1048576` | Initial TCP send socket buffer size in bytes (`net.inet.tcp.sendspace` `sysctl`(8)). |
| `network_receive_buffer_size` | `int` | no | `1048576` | Initial TCP receive socket buffer size in bytes (`net.inet.tcp.recvspace` `sysctl`(8)). |
| `network_receive_delayed_ack` | `int` | no | `0` | TCP delayed ACK setting (`net.inet.tcp.delayed_ack` `sysctl`(8)). |
| `network_connectivity_packages` | `list` of `str` | no | `["net/arping", "net/mtr@nox11"]` | Network diagnostic packages to install. |
| `network_extra_kernel_tunables[]` | `list` of `dict` | no | `[]` | Extra kernel tunables to set via `sysctl`(8). |
| `network_extra_kernel_tunables[].key` | `str` | **yes** | — | Name of the kernel tunable. |
| `network_extra_kernel_tunables[].value` | `raw` | **yes** | — | Desired value for the kernel tunable. |
| `network_extra_kernel_tunables[].min_version` | `str` | no | — | Minimum OS release version required to apply this tunable (skipped on older releases). |
| `network_extra_kernel_tunables[].description` | `str` | no | — | Human-readable description of the effect of recording the kernel tunable. |

#### Example Usage

```yaml
# Inventory (e.g. inventory/host_vars/controller.yml):
---
network_preserve_custom_configurations: '(igb|vtnet)([0-9]+_name|[0-9]+_[0-9]+)|bridge|.+up'

network_renamed_interfaces:
  - src: igb0
    dest: uplink0

network_base_interfaces:
  - name: uplink0
    ipv4: DHCP
    opts: -txcsum
  - name: lagg0
    ipv4: 192.168.2.10/24
    ipv6: accept_rtadv
    mtu: 9000

network_vlan_interfaces:
  - parent: igb1
    vlans:
      - tag: 10
        ipv4: 192.168.2.10/24
        ipv6: accept_rtadv
        opts: -rxcsum
      - tag: 20
        ipv4: SYNCDHCP
        ipv6: accept_rtadv
      - tag: 30
  - parent: igb20
    vlans:
      - tag: 40

network_bridge_interfaces:
  - name: bridge0
    members:
      - igb1.30
      - tap0
      - tap1
    ipv4: 192.168.30.15/24
    ipv6: accept_rtadv
  - name: bridge1
    members:
      - igb2.40
      - tap3
    ipv4: DHCP

network_default_route_ipv4: 192.168.2.1
network_default_route_ipv6: fe80::208:74ff:feda:625c%bridge0

network_dns_resolver:
  domain: lan
  search: prd.lan lan
  nameservers:
    - 192.168.2.53
    - 2606:4700:4700::1111
  options: edns0

network_extra_kernel_tunables:
- key: net.link.bridge.inherit_mac
  value: 1
  description: Inherit MAC address from the first bridge member
- key: net.inet6.ip6.stableaddr_netifsource
  value: 2
  min_version: 15.0
  description: Use MAC addressess for RFC7217 IPv6 addresses

# Playbook (e.g. playbook.yml):
---
- name: Bootstrap Nodes
  hosts: controller
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

- name: Configure Network
  hosts: controller
  become: true
  roles:
    - { role: ap_labs.freebsd_provisioning.network, tags: [network] }

# Execution:
ansible-playbook -v --diff -i inventory/controller.yml --tags bootstrap --tags network playbook.yml
```

### CLI Reference

To inspect the full argument specification, including nested schemas, choices, and usage examples, run:

```sh
ansible-doc -t role ap_labs.freebsd_provisioning.network
```
<!-- END_ANSIBLE_DOCS -->
