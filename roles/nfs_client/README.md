# NFS Client

Configures NFS client `rc.conf(5)` settings, kernel tunables, and `/etc/fstab` NFS mounts.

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

NFS client & shares with numeric owner mapping.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `nfs_client_access_cache` | `int` | no | `5` | NFS access results cache timeout in seconds (`nfs_access_cache` `rc.conf`(5) setting). |
| `nfs_client_bufpackets` | `int` | no | `64` | NFS client buffer packets setting (`nfs_bufpackets` `rc.conf`(5) setting). |
| `nfs_client_extra_kernel_settings[]` | `list` of `dict` | no | — | Extra runtime kernel tunables to set via `sysctl`(8). DEPRECATED: Replaced by `nfs_client_extra_kernel_tunables` for clearer terminology. |
| `nfs_client_extra_kernel_settings[].key` | `str` | **yes** | — | Name of the runtime kernel tunable. |
| `nfs_client_extra_kernel_settings[].value` | `raw` | **yes** | — | Desired value for the kernel tunable. |
| `nfs_client_extra_kernel_settings[].min_version` | `str` | no | — | Minimum OS release version required to apply this tunable (skipped on older releases). |
| `nfs_client_extra_kernel_settings[].description` | `str` | no | — | Human-readable description of the effect of recording the kernel tunable. |
| `nfs_client_extra_kernel_tunables[]` | `list` of `dict` | no | `[]` | Extra kernel tunables to set via `sysctl`(8). |
| `nfs_client_extra_kernel_tunables[].key` | `str` | **yes** | — | Name of the kernel tunable. |
| `nfs_client_extra_kernel_tunables[].value` | `raw` | **yes** | — | Desired value for the kernel tunable. |
| `nfs_client_extra_kernel_tunables[].min_version` | `str` | no | — | Minimum OS release version required to apply this tunable (skipped on older releases). |
| `nfs_client_extra_kernel_tunables[].description` | `str` | no | — | Human-readable description of the effect of recording the kernel tunable. |
| `nfs_client_shares[]` | `list` of `dict` | **yes** | — | List of NFS shares to mount via `/etc/fstab`. |
| `nfs_client_shares[].host` | `str` | **yes** | — | Hostname or IP address of the NFS server. |
| `nfs_client_shares[].src` | `path` | **yes** | — | Exported path of the NFS share. |
| `nfs_client_shares[].path` | `path` | **yes** | — | Local mountpoint path for the NFS share. |
| `nfs_client_shares[].opts` | `str` | **yes** | — | Mount options string. |

#### Example Usage

```yaml
# Inventory (e.g. inventory/group_vars/jail-hosts.yml):
---
nfs_client_extra_kernel_tunables:
  - key: vfs.nfs.debuglevel
    value: 1
    description: Set NFS debug level to 1
  - key: vfs.nfs.commit_on_close
    value: 1
    description: Enable write and commit on close

nfs_client_shares:
  - host: nfs-server.lan
    src: /exports/project-a
    path: /mnt/projects-a
    opts: nfsv4,rw
  - host: nfs-server.lan
    src: /exports/project-b
    path: /mnt/project-b
    opts: nfsv4,ro,bgnow,nolockd

# Playbook (e.g. playbook.yml):
---
- name: Bootstrap Nodes
  hosts: jail-hosts
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

- name: Configure NFS Client
  hosts: jail-hosts
  become: true
  roles:
    - { role: ap_labs.freebsd_provisioning.nfs_client, tags: [nfs_client] }

# Execution:
ansible-playbook -v --diff -i inventory/jail-hosts.yml --tags bootstrap --tags nfs_client playbook.yml
```

### CLI Reference

To inspect the full argument specification, including nested schemas, choices, and usage examples, run:

```sh
ansible-doc -t role ap_labs.freebsd_provisioning.nfs_client
```
<!-- END_ANSIBLE_DOCS -->
