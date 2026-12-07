# VM Bhyve

Loads `vmm(4)`, configures PCI passthrough devices, installs [vm-bhyve](https://github.com/freebsd/vm-bhyve) and UEFI firmware packages, configures the backing ZFS dataset, and sets VM autostart and host shutdown timeouts.

This role assumes ZFS-based storage, which is a limitation that may be lifted in the future.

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

`vm-bhyve` based virtual machine hosting.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `vm_bhyve_passthrough_devices` | `list` of `str` | no | `[]` | List of PCI devices reserved for passthrough via the `loader.conf`(5) `pptdevs` variable, in `bus/slot/function` notation, as shown by `pciconf -lv`. |
| `vm_bhyve_host_checks_disabled` | `bool` | no | `false` | Instruct `vm`(8) to bypass hardware virtualization support checks (`vm_disable_host_checks`). |
| `vm_bhyve_dataset` | `str` | **yes** | — | ZFS dataset name used by `vm-bhyve` to store VM configurations, disk images, and ISOs. |
| `vm_bhyve_startup_vms` | `list` of `str` | no | `[]` | Ordered list of virtual machine names to start automatically at boot (`vm_list`). |
| `vm_bhyve_startup_delay` | `int` | no | `10` | Delay in seconds between starting each VM in `vm_bhyve_startup_vms` (`vm_delay`). |
| `vm_bhyve_host_shutdown_soft_timeout` | `int` | no | `180` | Host graceful shutdown timeout in seconds (`rcshutdown_timeout` `rc.conf`(5) setting). |
| `vm_bhyve_host_shutdown_hard_timeout` | `int` | no | `240` | Kernel forced shutdown timeout in seconds (`kern.init_shutdown_timeout` `sysctl`(8) setting). |

#### Example Usage

```yaml
# Inventory (e.g. inventory/host_vars/hypervisor.yml):
---
vm_bhyve_passthrough_devices:
  - 2/0/0
  - 3/0/0

vm_bhyve_dataset: tank/vms

vm_bhyve_startup_vms:
  - jails-host-1
  - linux-vm-1

# Playbook (e.g. playbook.yml):
---
- name: Bootstrap Nodes
  hosts: hypervisor
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

- name: Configure vm-bhyve
  hosts: hypervisor
  become: true
  roles:
    - { role: ap_labs.freebsd_provisioning.vm_bhyve, tags: [vm_bhyve] }

# Execution:
ansible-playbook -v --diff -i inventory/hypervisor.yml --tags bootstrap --tags vm_bhyve playbook.yml
```

### CLI Reference

To inspect the full argument specification, including nested schemas, choices, and usage examples, run:

```sh
ansible-doc -t role ap_labs.freebsd_provisioning.vm_bhyve
```
<!-- END_ANSIBLE_DOCS -->
