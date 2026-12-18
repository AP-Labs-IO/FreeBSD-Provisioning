# ZFS

Imports ZFS data pools, manages encrypted datasets, schedules `zpool-scrub(8)` jobs, configures`devd(8)` and capacity alerting, tunes ARC memory limits, and sets up `zrepl(1)` based snapshotting and replication.

## Requirements

* A supported release of FreeBSD (see [supported releases](https://www.freebsd.org/security/#sup)).
* An already bootstrapped FreeBSD environment, i.e.:
  * With a Python runtime.
  * With key-based SSH access.
  * A functional `become` setup.
* The [`net-im/py-apprise`](https://github.com/caronc/apprise) tool with a working configuration.

The bootstrap set of requirements can be easily met by running the [`ap_labs.freebsd_provisioning.bootstrap`](../bootstrap/README.md) role as a precursor to this one, while installation and configuration for the `net-im/py-apprise` tool can be accomplished by running the [`ap_labs.freebsd_provisioning.monitoring`](../monitoring/README.md) role.

## Role Variables

<!-- BEGIN_ANSIBLE_DOCS -->
### Entrypoint: `main`

OpenZFS pool and datasets management, snapshotting and replication.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `zfs_installation_directory` | `str` | no | `libexec` | Directory within `user.localbase` where the `<freebsd_provisioning_installation_directory>/zfs` tree is created for installation of the role's scripts. |
| `zfs_data_pools` | `list` of `str` | no | `[]` | List of ZFS data pool names to import if not already active. |
| `zfs_encryption_keys_directory` | `path` | no | `/etc/zfs/keys` | Directory where ZFS dataset encryption keys are stored. |
| `zfs_encryption_datasets[]` | `list` of `dict` | no | `[]` | List of encrypted ZFS datasets and keys. |
| `zfs_encryption_datasets[].dataset` | `str` | **yes** | — | Full ZFS dataset path. |
| `zfs_encryption_datasets[].key` | `str` | **yes** | — | Raw encryption key for the dataset. |
| `zfs_create_data_pools_mnt_symlinks` | `bool` | no | `false` | Create convenience symlinks under `/mnt/<pool>` pointing to each imported data pool's mountpoint. |
| `zfs_pools_scrub_schedules[]` | `list` of `dict` | no | `[]` | `ansible.builtin.cron` schedules for the scrubbing of ZFS pools. |
| `zfs_pools_scrub_schedules[].pool` | `str` | **yes** | — | Name of the ZFS pool to scrub. |
| `zfs_pools_scrub_schedules[].minute` | `str` | no | — | Minute specification. |
| `zfs_pools_scrub_schedules[].hour` | `str` | no | — | Hour specification. |
| `zfs_pools_scrub_schedules[].day` | `str` | no | — | Day-of-the-month specification. |
| `zfs_pools_scrub_schedules[].weekday` | `str` | no | — | Day-of-the-week specification. |
| `zfs_pools_scrub_schedules[].special_time` | `str` | no | — | Special time specification. |
| `zfs_pools_capacity_monitoring_schedule` | `dict` | no | `{"minute": 0}` | `ansible.builtin.cron` schedule for checking ZFS pool capacity thresholds. |
| `zfs_pools_capacity_monitoring_schedule.minute` | `str` | no | — | Minute specification. |
| `zfs_pools_capacity_monitoring_schedule.hour` | `str` | no | — | Hour specification. |
| `zfs_pools_capacity_monitoring_schedule.day` | `str` | no | — | Day-of-the-month specification. |
| `zfs_pools_capacity_monitoring_schedule.weekday` | `str` | no | — | Day-of-the-week specification. |
| `zfs_pools_capacity_monitoring_schedule.special_time` | `str` | no | — | Special time specification. |
| `zfs_zpool_capacity_thresholds` | `dict` | no | `{"notice": 70, "warning": 80, "critical": 90}` | Percentage thresholds at which pool usage triggers Apprise notifications. |
| `zfs_zpool_capacity_thresholds.notice` | `int` | **yes** | — | Informational usage percentage threshold. |
| `zfs_zpool_capacity_thresholds.warning` | `int` | **yes** | — | Warning usage percentage threshold. |
| `zfs_zpool_capacity_thresholds.critical` | `int` | **yes** | — | Critical usage percentage threshold. |
| `zfs_replication_user` | `dict` | no | `{"name": "replicator", "group": "replicator"}` | User and group account used for `zrepl`(1) snapshotting & replication. |
| `zfs_replication_user.name` | `str` | **yes** | — | Replication username. |
| `zfs_replication_user.uid` | `int` | no | — | User ID. Defaults to the next available UID if not specified. |
| `zfs_replication_user.group` | `str` | **yes** | — | Primary group name for the replication user. |
| `zfs_replication_user.gid` | `int` | no | — | Group ID. Defaults to the next available GID if not specified. |
| `zfs_replication_target_host` | `str` | **yes** | — | FQDN or IP address of the `zrepl`(1) replication target host. SSH public keys for this host are expected to be found at the `files/replication/known_hosts` path of the project using this role. |
| `zfs_replication_target_port` | `int` | no | `22` | SSH port on `zfs_replication_target_host`. |
| `zfs_snapshotting_schedules[]` | `list` of `dict` | no | `[]` | List of `zrepl`(1) compliant snapshotting and push replication job definitions. |
| `zfs_snapshotting_schedules[].name` | `str` | **yes** | — | Name of the `zrepl`(1) job. |
| `zfs_snapshotting_schedules[].type` | `str` | no | `push` | Type of `zrepl`(1) job. |
| `zfs_snapshotting_schedules[].connect_raw` | `dict` | no | — | Raw `zrepl`(1) compliant `connect` configuration dictionary. |
| `zfs_snapshotting_schedules[].datasets` | `list` of `str` | **yes** | — | List of ZFS datasets included in this replication job. |
| `zfs_snapshotting_schedules[].snapshotting` | `str` | no | `periodic` | Snapshotting mode for the job. |
| `zfs_snapshotting_schedules[].prefix` | `str` | no | — | Snapshot name prefix (defaults to `<name>_`). |
| `zfs_snapshotting_schedules[].interval` | `str` | **yes** | — | Periodic snapshotting interval. |
| `zfs_snapshotting_schedules[].send` | `dict` | no | `{"send_properties": true}` | `zrepl`(1) send options dictionary. |
| `zfs_snapshotting_schedules[].pruning` | `dict` | **yes** | — | Sender and receiver snapshot pruning policies. |
| `zfs_snapshotting_schedules[].pruning.sender_raw` | `raw` | no | — | Custom `zrepl`(1) compliant `keep_sender` pruning policy list/object. |
| `zfs_snapshotting_schedules[].pruning.sender_grid` | `str` | no | — | `zrepl`(1) grid retention expression for sender snapshots (required if `sender_raw` is omitted). |
| `zfs_snapshotting_schedules[].pruning.receiver_raw` | `raw` | no | — | Custom `zrepl`(1) compliant `keep_receiver` pruning policy list/object. |
| `zfs_snapshotting_schedules[].pruning.receiver_grid` | `str` | no | — | `zrepl`(1) grid retention expression for receiver snapshots (required if `receiver_raw` is omitted). |
| `zfs_replication_monitoring_schedule` | `dict` | no | `{"minute": "*/15"}` | `ansible.builtin.cron` schedule for checking `zrepl`(1) snapshotting and replication health. |
| `zfs_replication_monitoring_schedule.minute` | `str` | no | — | Minute specification. |
| `zfs_replication_monitoring_schedule.hour` | `str` | no | — | Hour specification. |
| `zfs_replication_monitoring_schedule.day` | `str` | no | — | Day-of-the-month specification. |
| `zfs_replication_monitoring_schedule.weekday` | `str` | no | — | Day-of-the-week specification. |
| `zfs_replication_monitoring_schedule.special_time` | `str` | no | — | Special time specification. |
| `zfs_vdev_async_write_max_active` | `int` | no | `5` | Maximum concurrent asynchronous write I/O operations per vdev (`vfs.zfs.vdev.async_write_max_active` `sysctl`(8)). |
| `zfs_vdev_async_write_min_active` | `int` | no | `1` | Minimum concurrent asynchronous write I/O operations per vdev (`vfs.zfs.vdev.async_write_min_active` `sysctl`(8)). |
| `zfs_lowmem_callback_period` | `int` | no | `0` | Low memory callback period (`vm.lowmem_period` `sysctl`(8)). |
| `zfs_extra_loader_settings[]` | `list` of `dict` | no | `[]` | Extra `loader`(8) settings to configure via `sysctl`(8). |
| `zfs_extra_loader_settings[].key` | `str` | **yes** | — | Name of the loader setting. |
| `zfs_extra_loader_settings[].value` | `raw` | **yes** | — | Value for the loader setting. |
| `zfs_extra_loader_settings[].min_version` | `str` | no | — | Minimum OS release version required to apply this setting (skipped on older releases). |
| `zfs_extra_loader_settings[].description` | `str` | no | — | Human-readable description of the effect of recording the loader setting. |
| `zfs_services_memory_allocation` | `float` | no | `0` | Memory in GiB reserved for hosted services and excluded from ZFS ARC sizing. |
| `zfs_host_memory_reservation` | `float` | no | `0` | Memory in GiB reserved for general host overhead and excluded from ZFS ARC sizing. If this variable and `zfs_services_memory_allocation` are left at their default values (`0`), the corresponding `vfs.zfs.arc.max` & `vfs.zfs.arc.min` `sysctl`(8) tunables are left at their corresponding defaults (`0` in each case), which enables OpenZFS' dynamic ARC management. |
| `zfs_arc_min_multiplier` | `float` | no | `0.25` | Fraction (`0` to `1`) of computed `vfs.zfs.arc.max` assigned to `vfs.zfs.arc.min` when manual ARC sizing is active. This setting has no effect if both `zfs_services_memory_allocation` & `zfs_host_memory_reservation` are `0`. |
| `zfs_file_timestamp_precision` | `int` | no | `3` | File timestamp precision mode (`vfs.timestamp_precision` `sysctl`(8)). |
| `zfs_extra_kernel_settings[]` | `list` of `dict` | no | `[]` | Extra runtime kernel tunables to set via `sysctl`(8). DEPRECATED: Replaced by `zfs_extra_kernel_tunables` for clearer terminology. |
| `zfs_extra_kernel_settings[].key` | `str` | **yes** | — | Name of the runtime kernel tunable. |
| `zfs_extra_kernel_settings[].value` | `raw` | **yes** | — | Desired value for the kernel tunable. |
| `zfs_extra_kernel_settings[].min_version` | `str` | no | — | Minimum OS release version required to apply this tunable (skipped on older releases). |
| `zfs_extra_kernel_settings[].description` | `str` | no | — | Human-readable description of the effect of recording the kernel tunable. |
| `zfs_extra_kernel_tunables[]` | `list` of `dict` | no | `[]` | Extra runtime kernel tunables to set via `sysctl`(8). |
| `zfs_extra_kernel_tunables[].key` | `str` | **yes** | — | Name of the runtime kernel tunable. |
| `zfs_extra_kernel_tunables[].value` | `raw` | **yes** | — | Desired value for the kernel tunable. |
| `zfs_extra_kernel_tunables[].min_version` | `str` | no | — | Minimum OS release version required to apply this tunable (skipped on older releases). |
| `zfs_extra_kernel_tunables[].description` | `str` | no | — | Human-readable description of the effect of recording the kernel tunable. |

#### Example Usage

```yaml
# Inventory (e.g. inventory/group_vars/nas.yml):
---
zfs_data_pools:
  - tank
  - data
zfs_encryption_datasets:
  - dataset: tank/projects/project-a
    key: !vault |
      $ANSIBLE_VAULT;1.1;AES256
      65653663656334356636396431313037343931613932656164353038333833383735313939303436
      6664613932366161323436326432326664353735653133370a353238666339353833343233633761
      61323065346637346235323835383336653563333266343962636463643639343138316264336134
      3134646133656462350a323137313964373537646437373266363063326335363962353561656533
      6466
  - dataset: tank/projects/project-b
    key: !vault |
      $ANSIBLE_VAULT;1.1;AES256
      65653663656334356636396431313037343931613932656164353038333833383735313939303436
      6664613932366161323436326432326664353735653133370a353238666339353833343233633761
      61323065346637346235323835383336653563333266343962636463643639343138316264336134
      3134646133656462350a323137313964373537646437373266363063326335363962353561656533
      6466
zfs_pools_scrub_schedules:
  - pool: tank
    minute: 0
    hour: 3
    day: 1
  - pool: data
    minute: 0
    hour: 0
    day: 7
zfs_pools_capacity_monitoring_schedule:
  minute: 30
zfs_zpool_capacity_thresholds:
  notice: 60
  warning: 70
  critical: 80
zfs_replication_user:
  name: replicator
  group: replicator
zfs_replication_target_host: backups.example.com
zfs_snapshotting_schedules:
  - name: hourly
    connect_raw:
      type: ssh+stdinserver
      host: replication.example.com
      port: 22
      user: replicator
      identity_file: /home/replicator/.ssh/id_ed25519
      options:
        - StrictHostKeyChecking=yes
    datasets:
      - tank/projects/project-a
      - tank/projects/project-b
    interval: 1h
    pruning:
      sender_grid: 24x1h | 30x1d
      receiver_grid: 30x1d
  - name: cold-storage
    datasets:
      - data/archives
      - tank/attic
    prefix: cold_
    interval: 24h
    send:
      encrypted: "true"
    pruning:
      sender_grid: 30x1d | 12x1w
      receiver_grid: 12x1w
zfs_replication_monitoring_schedule:
  minute: "*/5"
zfs_extra_loader_settings:
  - key: vfs.zfs.sha512_impl
    value: avx2
    description: Set SHA-512 implementation to AVX2 optimized code path
  - key: vfs.zfs.deadman.enabled
    value: 1
    description: Enable ZFS deadman timer to detect stuck I/O operations
zfs_extra_kernel_tunables:
  - key: vfs.zfs.txg.timeout
    value: 10
    description: Increase transaction group delta to 10 seconds

# Playbook (e.g. playbook.yml):
---
- name: Bootstrap Nodes
  hosts: nas
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

- name: Configure Monitoring
  hosts: nas
  become: true
  roles:
    - { role: ap_labs.freebsd_provisioning.monitoring, tags: [monitoring] }

- name: Configure ZFS Services
  hosts: nas
  become: true
  roles:
    - { role: ap_labs.freebsd_provisioning.zfs, tags: [zfs] }

# Execution:
ansible-playbook -v --diff -i inventory/nas.yml --tags bootstrap --tags monitoring --tags zfs playbook.yml
```

### Entrypoint: `zrepl_common`

`filesystems/zrepl` installation and configuration.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `zfs_replication_user` | `dict` | no | — | User and group account used for `zrepl`(1) snapshotting & replication. See `main:zfs_replication_user` for a detailed description of the available options. |

### Entrypoint: `zrepl_source`

`filesystems/zrepl` replication source host configuration.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `zfs_replication_user` | `dict` | no | — | User and group account used for `zrepl`(1) snapshotting & replication. See `main:zfs_replication_user` for a detailed explanation. |
| `zfs_replication_monitoring_schedule` | `dict` | no | — | Cron schedule dictionary for checking `zrepl`(1) snapshotting and replication health. See `main:zfs_replication_monitoring_schedule` for a detailed explanation. |

### Entrypoint: `zrepl_target`

`filesystems/zrepl` replication target receiver host configuration.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `zfs_replication_user` | `dict` | no | — | User and group account used for `zrepl`(1) snapshotting & replication. See `main:zfs_replication_user` for a detailed explanation. |
| `zfs_replication_target_dataset` | `str` | **yes** | — | Full ZFS dataset path on the receiver host that stores incoming replicated snapshots. |

#### Example Usage

```yaml
# Inventory (e.g. inventory/host_vars/replication.yml):
---
zfs_replication_target_dataset: backups/replication

# Playbook (e.g. replication.yml):
---
- name: Configure ZFS replication targets
  hosts: replication
  become: true
  tasks:
    - name: Import snapshotting & replication common tasks
      ansible.builtin.import_role:
        name: ap_labs.freebsd_provisioning.zfs
        tasks_from: zrepl_common.yml

    - name: Import snapshotting & replication target tasks
      ansible.builtin.import_role:
        name: ap_labs.freebsd_provisioning.zfs
        tasks_from: zrepl_target.yml
  tags: [zfs]

# Execution:
ansible-playbook -v --diff -i inventory/replication.yml --tags zfs playbook.yml
```

### CLI Reference

To inspect the full argument specification, including nested schemas, choices, and usage examples, run:

```sh
ansible-doc -t role ap_labs.freebsd_provisioning.zfs
```
<!-- END_ANSIBLE_DOCS -->

## Dependencies

* A file holding all of the replication target hosts SSH public keys at `files/replication/known_hosts` path.

## Notes

At present, zrepl configuration installed by this role is limited to a single replication target host, and the replication job created on the latter is hardcoded to a type of `sync` and a serve type of `stdinserver`. These limitations will be progressively lifted to support multiple replication targets and to allow for more flexible customizations of the receiver replication job.
