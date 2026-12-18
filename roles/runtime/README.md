# Runtime

Applies runtime `sysctl(8)` hardening settings (side-channel mitigations, process visibility restrictions, ASLR, blackhole sockets), PID randomization, optional `mac_do(4)` rules, and socket queue tunables.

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

Runtime kernel security and tunables.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `runtime_somaxconn_size` | `int` | no | `2048` | Maximum pending socket connections queue size (`kern.ipc.soacceptqueue` `sysctl`(8)). |
| `runtime_kq_calloutmax` | `int` | no | `150000` | Maximum number of callouts allocated for `kqueue`(2) (`kern.kq_calloutmax` `sysctl`(8)). |
| `runtime_mac_do_rules` | `str` | no | — | `mac_do`(4) policy rule string applied to the `security.mac.do.rules` `sysctl`(8) when the `mac_do` kernel module is loaded. |
| `runtime_extra_kernel_settings[]` | `list` of `dict` | no | `[]` | Extra runtime kernel tunables to set via `sysctl`(8). DEPRECATED: Replaced by `runtime_extra_kernel_tunables` for clearer terminology. |
| `runtime_extra_kernel_settings[].key` | `str` | **yes** | — | Name of the runtime kernel tunable. |
| `runtime_extra_kernel_settings[].value` | `raw` | **yes** | — | Desired value for the kernel tunable. |
| `runtime_extra_kernel_settings[].min_version` | `str` | no | — | Minimum OS release version required to apply this tunable (skipped on older releases). |
| `runtime_extra_kernel_settings[].description` | `str` | no | — | Human-readable description of the effect of recording the kernel tunable. |
| `runtime_extra_kernel_tunables[]` | `list` of `dict` | no | `[]` | Extra runtime kernel tunables to set via `sysctl`(8). |
| `runtime_extra_kernel_tunables[].key` | `str` | **yes** | — | Name of the runtime kernel tunable. |
| `runtime_extra_kernel_tunables[].value` | `raw` | **yes** | — | Desired value for the kernel tunable. |
| `runtime_extra_kernel_tunables[].min_version` | `str` | no | — | Minimum OS release version required to apply this tunable (skipped on older releases). |
| `runtime_extra_kernel_tunables[].description` | `str` | no | — | Human-readable description of the effect of recording the kernel tunable. |

#### Example Usage

```yaml
# Inventory (e.g. inventory/group_vars/all.yml):
---
runtime_mac_do_rules: gid=0>uid=0,gid=*,+gid=*

runtime_extra_kernel_tunables:
  - key: kern.ipc.somaxconn
    value: 4096
    description: Increase the pending socket connection queue size

# Playbook (e.g. playbook.yml):
---
- name: Bootstrap Nodes
  hosts: all
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

- name: Configure runtime state
  hosts: all
  become: true
  roles:
    - { role: ap_labs.freebsd_provisioning.runtime, tags: [runtime] }

# Execution:
ansible-playbook -v --diff -i inventory/all.yml --tags bootstrap --tags runtime playbook.yml
```

### CLI Reference

To inspect the full argument specification, including nested schemas, choices, and usage examples, run:

```sh
ansible-doc -t role ap_labs.freebsd_provisioning.runtime
```
<!-- END_ANSIBLE_DOCS -->
