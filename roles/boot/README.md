# Boot

Configures boot-time settings such as kernel modules, loader settings, early `rc(8)` settings, keymap, timezone, EFI mountpoint, and swap devices, as documented by `loader(8)`, `loader.conf(5)`, `rc(8)`, & `rc.conf(5)`.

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

Loader and early `rc`(8) configurations.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `boot_kernel_modules` | `list` of `str` | no | `[]` | List of kernel modules to load at boot. |
| `boot_extra_loader_settings[]` | `list` of `dict` | no | `[]` | Extra `loader`(8) settings to configure via `sysctl`(8). |
| `boot_extra_loader_settings[].key` | `str` | **yes** | — | Name of the loader setting. |
| `boot_extra_loader_settings[].value` | `raw` | **yes** | — | Value for the loader setting. |
| `boot_extra_loader_settings[].min_version` | `str` | no | — | Minimum OS release version required to apply this setting (skipped on older releases). |
| `boot_extra_loader_settings[].description` | `str` | no | — | Human-readable description of the effect of recording the loader setting. |
| `boot_keymap` | `str` | **yes** | — | Desired system console keymap. |
| `boot_timezone` | `str` | **yes** | — | Desired system timezone. |
| `boot_crash_dump_device` | `str` | no | `AUTO` | Device to which crash dumps should be written, according to the `dumpdev` `rc.conf`(5) setting. |
| `boot_extra_rc_settings[]` | `list` of `dict` | no | — | Extra early `rc.conf`(5) settings that require a reboot. DEPRECATED: Replaced by `boot_extra_early_rc_settings` for clearer terminology. |
| `boot_extra_rc_settings[].key` | `str` | **yes** | — | Name of the `rc.conf`(5) setting. |
| `boot_extra_rc_settings[].value` | `raw` | **yes** | — | Desired value for the setting. |
| `boot_extra_rc_settings[].min_version` | `str` | no | — | Minimum OS release version required to apply this setting (skipped on older releases). |
| `boot_extra_rc_settings[].description` | `str` | no | — | Human-readable description of the effect of recording the `rc.conf`(5) setting. |
| `boot_extra_early_rc_settings[]` | `list` of `dict` | no | — | Extra early `rc.conf`(5) settings that require a reboot. |
| `boot_extra_early_rc_settings[].key` | `str` | **yes** | — | Name of the `rc.conf`(5) setting. |
| `boot_extra_early_rc_settings[].value` | `raw` | **yes** | — | Desired value for the setting. |
| `boot_extra_early_rc_settings[].min_version` | `str` | no | — | Minimum OS release version required to apply this setting (skipped on older releases). |
| `boot_extra_early_rc_settings[].description` | `str` | no | — | Human-readable description of the effect of recording the `rc.conf`(5) setting. |
| `boot_moused_enabled` | `bool` | no | `true` | Enable and start the console mouse daemon (`moused`(8)). |
| `boot_efi_partition` | `path` | no | `/dev/gpt/efiboot0` | Device path of the EFI system partition mounted at `/boot/efi`. |
| `boot_swap_devices` | `list` of `path` | no | — | List of full device paths to activate as swap (replaces stock swap devices when defined). |

#### Example Usage

```yaml
# Inventory (e.g. inventory/group_vars/all.yml):
---
boot_kernel_modules:
  - zfs
  - crypto
  - cryptodev
  - aesni
  - mac_do
boot_extra_loader_settings:
  - key: autoboot_delay
    value: 2
    description: Set boot delay to 2 seconds
  - key: security.bsd.allow_destructive_dtrace
    value: 0
    description: Disallow destructive DTrace
boot_extra_early_rc_settings:
  - key: ntpd_sync_on_start
    value: "YES"
    description: Synchronize time on boot

# Playbook (e.g. playbook.yml):
---
- name: Bootstrap Nodes
  hosts: all
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

- name: Configure Early Boot Environment
  hosts: all
  become: true
  roles:
    - { role: ap_labs.freebsd_provisioning.boot, tags: [boot] }

# Execution:
ansible-playbook -v --diff -i inventory/all.yml --tags bootstrap --tags boot playbook.yml
```

### CLI Reference

To inspect the full argument specification, including nested schemas, choices, and usage examples, run:

```sh
ansible-doc -t role ap_labs.freebsd_provisioning.boot
```
<!-- END_ANSIBLE_DOCS -->
