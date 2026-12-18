# NFS Server

Configures an NFSv4-only server that defaults to a TCP-only transport, relying exclusively on the numeric "owner_names" mechanism for ownership information synchronization, thus fully eliminating the need of running the `nfsuserd(8)` daemon.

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

NFSv4-only server with numeric owner mapping and TCP transport.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `nfs_server_fha_write_locality` | `int` | no | `0` | Enable or disable File Handle Affinity (FHA) write locality (`vfs.nfsd.fha.write` `sysctl`(8)). |
| `nfs_server_extra_loader_settings[]` | `list` of `dict` | no | `[]` | Extra `loader`(8) settings to configure via `sysctl`(8). |
| `nfs_server_extra_loader_settings[].key` | `str` | **yes** | — | Name of the loader setting. |
| `nfs_server_extra_loader_settings[].value` | `raw` | **yes** | — | Value for the loader setting. |
| `nfs_server_extra_loader_settings[].min_version` | `str` | no | — | Minimum OS release version required to apply this setting (skipped on older releases). |
| `nfs_server_extra_loader_settings[].description` | `str` | no | — | Human-readable description of the effect of recording the loader setting. |
| `nfs_server_nfsd_flags` | `str` | no | `-t` | Base command-line flags passed to `nfsd`(8). The --maxthreads option is automatically appended to `nfs_server_nfsd_flags` with a value computed by the expression 32*{{ ansible_facts['processor_count'] }}. |
| `nfs_server_exports_file_path` | `path` | no | `nfs_server/exports` | Path within the project's `files` directory to the `exports`(5) file to install. |
| `nfs_server_extra_kernel_settings[]` | `list` of `dict` | no | `[]` | Extra runtime kernel tunables to set via `sysctl`(8). DEPRECATED: Replaced by `nfs_server_extra_kernel_tunables` for clearer terminology. |
| `nfs_server_extra_kernel_settings[].key` | `str` | **yes** | — | Name of the runtime kernel tunable. |
| `nfs_server_extra_kernel_settings[].value` | `raw` | **yes** | — | Desired value for the kernel tunable. |
| `nfs_server_extra_kernel_settings[].min_version` | `str` | no | — | Minimum OS release version required to apply this tunable (skipped on older releases). |
| `nfs_server_extra_kernel_settings[].description` | `str` | no | — | Human-readable description of the effect of recording the kernel tunable. |
| `nfs_server_extra_kernel_tunables[]` | `list` of `dict` | no | `[]` | Extra runtime kernel tunables to set via `sysctl`(8). |
| `nfs_server_extra_kernel_tunables[].key` | `str` | **yes** | — | Name of the runtime kernel tunable. |
| `nfs_server_extra_kernel_tunables[].value` | `raw` | **yes** | — | Desired value for the kernel tunable. |
| `nfs_server_extra_kernel_tunables[].min_version` | `str` | no | — | Minimum OS release version required to apply this tunable (skipped on older releases). |
| `nfs_server_extra_kernel_tunables[].description` | `str` | no | — | Human-readable description of the effect of recording the kernel tunable. |

#### Example Usage

```yaml
# Inventory (e.g. inventory/host_vars/nfs-server.yml):
---
nfs_server_extra_loader_settings:
  - key: kern.ipc.nmbclusters
    value: 65536
    description: Set the number of network mbuf clusters

nfs_server_extra_kernel_tunables:
  - key: vfs.nfsd.enable_stringtouid
    value: 1
    description: Use numeric owner names

# Playbook (e.g. playbook.yml):
---
- name: Bootstrap Nodes
  hosts: nfs-server
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

- name: Configure NFSv4 Server
  hosts: nfs-server
  become: true
  roles:
    - { role: ap_labs.freebsd_provisioning.nfs_server, tags: [nfs_server] }

# Execution:
ansible-playbook -v --diff -i inventory/nfs-server.yml --tags bootstrap --tags nfs_server playbook.yml
```

### CLI Reference

To inspect the full argument specification, including nested schemas, choices, and usage examples, run:

```sh
ansible-doc -t role ap_labs.freebsd_provisioning.nfs_server
```
<!-- END_ANSIBLE_DOCS -->
