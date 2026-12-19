# Monitoring

Configures `watchdogd(8)`, `smartd(8)`, `collectd(8)`, `blocklistd(8)`, `pf(4)` integration, and [Apprise](https://github.com/caronc/apprise)-based alerting scripts for hosts and services health monitoring.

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

System and services health monitoring.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `monitoring_installation_directory` | `str` | no | `libexec` | Directory within `user.localbase` where the `<freebsd_provisioning_installation_directory>/monitoring` tree is created for installation of the role's scripts. |
| `monitoring_watchdogd_flags` | `str` | no | `--pretimeout 10 --pretimeout-action log,printf` | Launch flags for the `watchdogd`(8) service. |
| `monitoring_smartd_poll_interval` | `int` | no | `300` | Disk polling interval in seconds for `smartd`(8). |
| `monitoring_smartd_alert_recipient` | `str` | no | — | User recipient of `smartd`(8) alerts. DEPRECATED: Replaced by `monitoring_smartd_alerts_recipient` for clearer terminology. |
| `monitoring_smartd_alerts_recipient` | `str` | no | `root` | User recipient of `smartd`(8) alerts. |
| `monitoring_smartd_drivedb_update_schedule` | `dict` | no | `{"special_time": "weekly"}` | `ansible.builtin.cron` schedule for the `smartd`(8) `drivedb` update job. |
| `monitoring_smartd_drivedb_update_schedule.minute` | `str` | no | — | Minute specification. |
| `monitoring_smartd_drivedb_update_schedule.hour` | `str` | no | — | Hour specification. |
| `monitoring_smartd_drivedb_update_schedule.day` | `str` | no | — | Day-of-the-month specification. |
| `monitoring_smartd_drivedb_update_schedule.weekday` | `str` | no | — | Day-of-the-week specification. |
| `monitoring_smartd_drivedb_update_schedule.special_time` | `str` | no | — | Special time specification. |
| `monitoring_nvme_controllers[]` | `list` of `dict` | no | `[]` | List of NVMe controllers to monitor via `smartd`(8). |
| `monitoring_nvme_controllers[].node` | `str` | **yes** | — | Device node name of the NVMe controller. |
| `monitoring_nvme_controllers[].info_temp` | `int` | no | — | Informational temperature threshold in Celsius. Defaults to `monitoring_nvme_info_temp` if not specified. |
| `monitoring_nvme_controllers[].critic_temp` | `int` | no | — | Critical temperature threshold in Celsius. Defaults to `monitoring_nvme_critic_temp` if not specified. |
| `monitoring_nvme_info_temp` | `int` | no | `65` | Default informational temperature threshold in Celsius for NVMe controllers. |
| `monitoring_nvme_critic_temp` | `int` | no | `70` | Default critical temperature threshold in Celsius for NVMe controllers. |
| `monitoring_disks[]` | `list` of `dict` | no | `[]` | List of SATA/SAS/virtio disks to monitor via `smartd`(8). |
| `monitoring_disks[].node` | `str` | **yes** | — | Device node name of the disk. |
| `monitoring_disks[].info_temp` | `int` | no | — | Informational temperature threshold in Celsius. Defaults to `monitoring_disk_info_temp` if not specified. |
| `monitoring_disks[].critic_temp` | `int` | no | — | Critical temperature threshold in Celsius. Defaults to `monitoring_disk_critic_temp` if not specified. |
| `monitoring_disk_info_temp` | `int` | no | `45` | Default informational temperature threshold in Celsius for disks. |
| `monitoring_disk_critic_temp` | `int` | no | `50` | Default critical temperature threshold in Celsius for disks. |
| `monitoring_ipmi_monitoring_schedule` | `dict` | no | `{"special_time": "daily"}` | `ansible.builtin.cron` schedule for IPMI SEL capacity and chassis fault checks. |
| `monitoring_ipmi_monitoring_schedule.minute` | `str` | no | — | Minute specification. |
| `monitoring_ipmi_monitoring_schedule.hour` | `str` | no | — | Hour specification. |
| `monitoring_ipmi_monitoring_schedule.day` | `str` | no | — | Day-of-the-month specification. |
| `monitoring_ipmi_monitoring_schedule.weekday` | `str` | no | — | Day-of-the-week specification. |
| `monitoring_ipmi_monitoring_schedule.special_time` | `str` | no | — | Special time specification. |
| `monitoring_collectd_interval` | `int` | no | `10` | Default `collectd`(8) metrics collection interval in seconds. |
| `monitoring_collectd_socket_path` | `path` | no | `/var/run/collectd-unixsock` | Filesystem path to the `collectd`(8) UNIX domain socket. |
| `monitoring_collectd_socket_group` | `str` | no | `wheel` | Group ownership of the `collectd`(8) UNIX domain socket. |
| `monitoring_collectd_socket_perms` | `str` | no | `0770` | File mode permissions of the `collectd`(8) UNIX domain socket. |
| `monitoring_devfs_ruleset_number` | `int` | no | `10` | `devfs`(8) ruleset number for unprivileged disk temperature monitoring. |
| `monitoring_collectd_ignore_interfaces` | `list` of `str` | no | `["lo0", "ipfw0", "pflog0", "pfsync0", "plip0", "epair", "bridge"]` | Network interfaces to exclude from `collectd`(8) interface metrics. |
| `monitoring_collectd_ignore_mountpoints` | `list` of `str` | no | `["/usr/src", "/usr/ports", "/var/run"]` | Filesystem mountpoints to exclude from `collectd`(8) disk usage metrics. |
| `monitoring_collectd_graphite_host` | `str` | **yes** | — | Hostname or IP address of the Graphite server receiving `collectd`(8) metrics. |
| `monitoring_collectd_graphite_port` | `int` | no | `2003` | TCP port of the `monitoring_collectd_graphite_host` Graphite server. |
| `monitoring_collectd_graphite_prefix` | `str` | no | — | Metrics prefix for Graphite. Defaults to the node's first inventory group followed by a dot, or the `standalone.` literal string. |
| `monitoring_alert_targets[]` | `list` of `dict` | no | `[]` | List of Apprise notification targets notifications are sent to. |
| `monitoring_alert_targets[].url` | `str` | **yes** | — | Supported Apprise notification URL. |
| `monitoring_alert_targets[].config` | `dict` | no | — | Key-value configuration options for the corresponding Apprise URL. |
| `monitoring_alert_targets[].tags` | `list` of `str` | **yes** | — | List of Apprise tags routed to this notification target. |
| `monitoring_base_services_monitoring_schedule` | `dict` | no | `{"minute": "*/5"}` | `ansible.builtin.cron` schedule for checking core monitoring daemons. |
| `monitoring_base_services_monitoring_schedule.minute` | `str` | no | — | Minute specification. |
| `monitoring_base_services_monitoring_schedule.hour` | `str` | no | — | Hour specification. |
| `monitoring_base_services_monitoring_schedule.day` | `str` | no | — | Day-of-the-month specification. |
| `monitoring_base_services_monitoring_schedule.weekday` | `str` | no | — | Day-of-the-week specification. |
| `monitoring_base_services_monitoring_schedule.special_time` | `str` | no | — | Special time specification. |

#### Example Usage

```yaml
# Inventory (e.g. inventory/group_vars/all.yml):
---
monitoring_smartd_drivedb_update_schedule:
  special_time: monthly
monitoring_nvme_controllers:
  - node: nvme0
    info_temp: 50
    critic_temp: 55
  - node: nvme1
    critic_temp: 50
  - node: nvme2
monitoring_disks:
  - node: ada0
    info_temp: 30
    critic_temp: 40
  - node: ada1
    info_temp: 35
  - node: ada2
monitoring_ipmi_monitoring_schedule:
  hour: 0
  minute: 30
monitoring_collectd_graphite_prefix: production.node-01.
monitoring_alert_targets:
  - url: mailtos://smtp.example.com:587
    config:
      user: sender@example.com
      password: !vault |
        $ANSIBLE_VAULT;1.1;AES256
        65653663656334356636396431313037343931613932656164353038333833383735313939303436
        6664613932366161323436326432326664353735653133370a353238666339353833343233633761
        61323065346637346235323835383336653563333266343962636463643639343138316264336134
        3134646133656462350a323137313964373537646437373266363063326335363962353561656533
        6466
      from: "root@{{ ansible_facts['fqdn'] }}"
      to: recipient@example.com
    tags:
      - operations
      - critical
  - url: slack://<workspace_id>/<app_id>/<token>
    tags:
      - smartd
      - zfs
      - replication
      - ipmi

# Playbook (e.g. playbook.yml):
---
- name: Bootstrap Nodes
  hosts: all
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

- name: Configure Monitoring
  hosts: all
  become: true
  roles:
    - { role: ap_labs.freebsd_provisioning.monitoring, tags: [monitoring] }

# Execution:
ansible-playbook -v --diff -i inventory/all.yml --tags bootstrap --tags monitoring playbook.yml
```

### Entrypoint: `monitoring_jails`

Jails health monitoring.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `monitoring_jails` | `str` | no | `""` | Space-separated list of jail names to monitor. |
| `monitoring_jails_monitoring_schedule` | `dict` | no | `{"minute": "*/5"}` | `ansible.builtin.cron` schedule for checking jail availability. |
| `monitoring_jails_monitoring_schedule.minute` | `str` | no | — | Minute specification. |
| `monitoring_jails_monitoring_schedule.hour` | `str` | no | — | Hour specification. |
| `monitoring_jails_monitoring_schedule.day` | `str` | no | — | Day-of-the-month specification. |
| `monitoring_jails_monitoring_schedule.weekday` | `str` | no | — | Day-of-the-week specification. |
| `monitoring_jails_monitoring_schedule.special_time` | `str` | no | — | Special time specification. |

#### Example Usage

```yaml
# Inventory (e.g. inventory/group_vars/jail-hosts.yml):
---
  monitoring_jails_monitoring_schedule:
    minute: "*/15"

# Playbook (e.g. playbook.yml):
---
- name: Bootstrap Nodes
  hosts: jail-hosts
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

- name: Configure Jails Monitoring
  hosts: jail-hosts
  become: true
  tasks:
    - name: Import jail monitoring tasks
      ansible.builtin.import_role:
        name: ap_labs.freebsd_provisioning.monitoring
        tasks_from: monitoring_jails.yml
  tags: [monitoring-jails, never]

# Execution:
ansible-playbook -v --diff -i inventory/jail-hosts.yml --tags monitoring-jails playbook.yml
```

### Entrypoint: `monitoring_extra_services`

Extra services health monitoring.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `monitoring_extra_services` | `str` | no | `""` | Space-separated list of additional `rc`(8) service names to monitor. |
| `monitoring_extra_services_monitoring_schedule` | `dict` | no | `{"minute": "*/5"}` | `ansible.builtin.cron` schedule for checking extra services availability. |
| `monitoring_extra_services_monitoring_schedule.minute` | `str` | no | — | Minute specification. |
| `monitoring_extra_services_monitoring_schedule.hour` | `str` | no | — | Hour specification. |
| `monitoring_extra_services_monitoring_schedule.day` | `str` | no | — | Day-of-the-month specification. |
| `monitoring_extra_services_monitoring_schedule.weekday` | `str` | no | — | Day-of-the-week specification. |
| `monitoring_extra_services_monitoring_schedule.special_time` | `str` | no | — | Special time specification. |

#### Example Usage

```yaml
# Inventory (e.g. inventory/group_vars/database.yml):
---
monitoring_extra_services_monitoring_schedule:
  minute: "*/15"

# Playbook (e.g. playbook.yml):
---
- name: Bootstrap Nodes
  hosts: database
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

- name: Configure Extra Services Monitoring
  hosts: database
  become: true
  tasks:
    - name: Import extra services monitoring tasks
      ansible.builtin.import_role:
        name: ap_labs.freebsd_provisioning.monitoring
        tasks_from: monitoring_extra_services.yml
  tags: [monitoring-extra-services, never]

# Execution:
ansible-playbook -v --diff -i inventory/database.yml --tags monitoring-extra-services playbook.yml
```

### CLI Reference

To inspect the full argument specification, including nested schemas, choices, and usage examples, run:

```sh
ansible-doc -t role ap_labs.freebsd_provisioning.monitoring
```
<!-- END_ANSIBLE_DOCS -->
