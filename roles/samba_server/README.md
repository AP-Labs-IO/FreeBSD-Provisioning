# Samba Server

Installs and configures a standalone [Samba](https://gitlab.com/samba-freebsd/samba) server with local user credentials management, with TCP/IP only networking
(no NetBIOS support) and advertized over mDNS by Avahi, leveraging ZFS shadow copy and macOS `vfs_fruit(8)` integration.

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

Standalone Samba server with Avahi mDNS discovery.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `samba_server_sensitive_logging_disabled` | `bool` | no | `true` | Disable output logging for tasks handling sensitive information. |
| `samba_server_version` | `int` | no | `424` | Samba port version suffix to install. |
| `samba_server_workgroup` | `str` | **yes** | — | SMB workgroup name configured in `smb4.conf`(5). |
| `samba_server_description` | `str` | no | `%h` | Server description string for `server string` in `smb4.conf`(5). |
| `samba_server_xattr_maxsize` | `int` | no | `2097152` | Maximum extended attribute size in bytes (`max xattr size` in `smb4.conf`(5)). |
| `samba_server_icon` | `str` | no | `Xserve` | Device icon model advertised to macOS clients via `vfs_fruit`(8) and Avahi. |
| `samba_server_shares[]` | `list` of `dict` | no | `[]` | List of shares exported via `smb4_shares.conf`. |
| `samba_server_shares[].name` | `str` | **yes** | — | Share name. |
| `samba_server_shares[].comment` | `str` | no | — | Human-readable share comment. Defaults to the share name if not specified. |
| `samba_server_shares[].path` | `path` | **yes** | — | Local filesystem path exported by the share. |
| `samba_server_shares[].browsable` | `str` | no | `yes` *(choices: `yes`, `no`)* | Whether the share is visible in browse lists. |
| `samba_server_shares[].read_only` | `str` | no | `no` *(choices: `yes`, `no`)* | Whether the share is exported read-only. |
| `samba_server_shares[].guests` | `str` | no | `no` *(choices: `yes`, `no`)* | Whether guest access is permitted on the share. |
| `samba_server_shares[].time_machine` | `bool` | no | `false` | Advertise Apple Time Machine support for the share via `vfs_fruit`(8). |
| `samba_server_shares[].shadow_copies` | `dict` | no | — | ZFS snapshot shadow copy configuration via `vfs_shadow_copy2`(8). |
| `samba_server_shares[].shadow_copies.snapdir` | `str` | no | `.zfs/snapshot` | Relative path to the snapshots directory. |
| `samba_server_shares[].shadow_copies.format` | `str` | **yes** | — | Snapshot timestamp format string for `shadow:format`. |
| `samba_server_shares[].shadow_copies.sort` | `str` | no | `desc` *(choices: `asc`, `desc`)* | Sort order for shadow copies. |
| `samba_server_shares[].shadow_copies.localtime` | `str` | no | `yes` *(choices: `yes`, `no`)* | Interpret snapshot timestamps in local time rather than UTC. |
| `samba_server_users[]` | `list` of `dict` | no | `[]` | List of Samba users synchronized into the local `smbpasswd`(8) database. |
| `samba_server_users[].name` | `str` | **yes** | — | Samba username (must match an existing system user). |
| `samba_server_users[].password` | `str` | **yes** | — | Password recorded for the user in Samba's password database. |

#### Example Usage

```yaml
# Inventory (e.g. inventory/host_vars/nas.yml):
---
samba_server_workgroup: MY_ORGANIZATION

samba_server_shares:
  - name: project_a
    comment: Project A
    path: /mnt/projects/project-a
  - name: archive
    comment: Archives
    path: /mnt/archive
    read_only: "yes"
    guests: "yes"
  - name: backups
    comment: Backups
    path: /mnt/backups
    time_machine: true
    shadow_copies:
      snapdir: .zfs/snapshot
      format: "%Y-%m-%d-%H%M"
      sort: desc
      localtime: "yes"

samba_server_users:
  - name: alice
    password: !vault |
      $ANSIBLE_VAULT;1.1;AES256
      65653663656334356636396431313037343931613932656164353038333833383735313939303436
      6664613932366161323436326432326664353735653133370a353238666339353833343233633761
      61323065346637346235323835383336653563333266343962636463643639343138316264336134
      3134646133656462350a323137313964373537646437373266363063326335363962353561656533
      6466

# Playbook (e.g. playbook.yml):
---
- name: Bootstrap Nodes
  hosts: nas
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

- name: Configure Samba Server
  hosts: nas
  become: true
  roles:
    - { role: ap_labs.freebsd_provisioning.samba_server, tags: [samba_server] }

# Execution:
ansible-playbook -v --diff -i inventory/nas.yml --tags bootstrap --tags samba_server playbook.yml
```

### CLI Reference

To inspect the full argument specification, including nested schemas, choices, and usage examples, run:

```sh
ansible-doc -t role ap_labs.freebsd_provisioning.samba_server
```
<!-- END_ANSIBLE_DOCS -->
