# Host Tuning

Configures CPU C-states, package-level power control, CPU microcode firmware loading, and ATA storage idle/APM/AAM power management via `camcontrol(8)`.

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

Low-level host tuning.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `host_tuning_installation_directory` | `str` | no | `libexec` | Directory within `user.localbase` where the `<host_tuning_namespace>/host_tuning` tree is created for installation of the role's scripts. |
| `host_tuning_namespace` | `str` | no | `ap-labs` | Collection's namespace directory under `host_tuning_installation_directory`. |
| `host_tuning_performance_cx_lowest` | `str` | no | `Cmax` | Lowest CPU idle C-state allowed while on AC power, i.e. `rc.conf`(5)'s `performance_cx_lowest` setting. |
| `host_tuning_economy_cx_lowest` | `str` | no | `Cmax` | Lowest CPU idle C-state allowed while on battery/economy power, i.e. `rc.conf`(5)'s `economy_cx_lowest` setting. |
| `host_tuning_cpu_package_level_power_control` | `int` | no | `0` | Whether CPU power settings are controlled at the CPU package level or not, according to the `machdep.hwpstate_pkg_ctrl` `sysctl`(8). |
| `host_tuning_storage_pm_enabled` | `bool` | no | `true` | Enable storage power management script installation and `rc`(8) service control. |
| `host_tuning_storage_pm_ata_devices[]` | `list` of `dict` | no | `[]` | List of ATA storage devices for which to configure power management via `camcontrol`(8). |
| `host_tuning_storage_pm_ata_devices[].node` | `str` | **yes** | — | Device node name. |
| `host_tuning_storage_pm_ata_devices[].idle_seconds` | `int` | no | — | Idle spindown timer in seconds. Defaults to `host_tuning_storage_pm_ata_devices_idle_seconds` if not specified. |
| `host_tuning_storage_pm_ata_devices[].apm_level` | `int` | no | — | Advanced Power Management (APM) level (disables APM when omitted). |
| `host_tuning_storage_pm_ata_devices[].aam_level` | `raw` | no | — | Automatic Acoustic Management (AAM) level integer, or `skip` to leave unchanged (disables AAM when omitted). |
| `host_tuning_storage_pm_ata_devices_idle_seconds` | `int` | no | `0` | Default idle timer in seconds for ATA devices added to `host_tuning_storage_pm_ata_devices`. |

#### Example Usage

```yaml
# Inventory (e.g. inventory/group_vars/all.yml):
---
host_tuning_storage_pm_ata_devices:
  - node: ada0
    idle_seconds: 900
    apm_level: 128
  - node: ada1
    aam_level: skip

# Playbook (e.g. playbook.yml):
---
- name: Bootstrap Nodes
  hosts: all
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

- name: Tune Host Settings
  hosts: all
  become: true
  roles:
    - { role: ap_labs.freebsd_provisioning.host_tuning, tags: [host_tuning] }

# Execution:
ansible-playbook -v --diff -i inventory/all.yml --tags bootstrap --tags host_tuning playbook.yml
```

### CLI Reference

To inspect the full argument specification, including nested schemas, choices, and usage examples, run:

```sh
ansible-doc -t role ap_labs.freebsd_provisioning.host_tuning
```
<!-- END_ANSIBLE_DOCS -->
