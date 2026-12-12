# Bastille

Installs and configures the [Bastille](https://bastillebsd.org/projects/bastille/) jail manager, including ZFS integration, release bootstrapping, and a create-jail helper script.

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

Bastille-based jail hosting.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `bastille_prefix` | `path` | no | — | Path that will serve as mountpoint for `bastille_zfs_zpool` (defaults to `<localbase>/bastille`, with `localbase` being the local base directory of the target node, as determined by the `user.localbase` `sysctl`(8)). |
| `bastille_tzdata` | `str` | no | `""` | Timezone of the deployed jails (empty string inherits the host's timezone). |
| `bastille_zfs_enable` | `str` | no | `YES` *(choices: `YES`, `NO`)* | Whether to enable or disable ZFS support. |
| `bastille_zfs_zpool` | `str` | no | `zroot` | The ZFS pool where Bastille will host jails, releases, templates, backups, etc. |
| `bastille_default_release` | `str` | no | `14.4-RELEASE` | FreeBSD release used by default when deploying jails via the included helper script. |
| `bastille_default_ip_options` | `str` | no | `DHCP SLAAC` | IP options used by default when deploying jails via the included helper script. |
| `bastille_ops_path` | `path` | no | `/root` | Path where the Bastille "deployment operations" tree of the included helper script is created. |
| `bastille_releases` | `list` of `str` | **yes** | — | List of FreeBSD releases that Bastille should bootstrap. Should include the release listed in `bastille_default_release`. |
| `bastille_templates_repository` | `str` | **yes** | — | URL of the Bastille templates Git repository used by the included jail creation helper script. |

#### Example Usage

```yaml
# Inventory (e.g. inventory/group_vars/jail-hosts.yml):
---
bastille_releases:
  - 14.5-RELEASE
  - 15.1-RELEASE
bastille_default_release: 15.1-RELEASE
bastille_templates_repository: https://github.com/example/bastille-templates.git

# Playbook (e.g. playbook.yml):
---
- name: Bootstrap Nodes
  hosts: jail-hosts
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

- name: Configure Bastille Jail Hosting
  hosts: jail-hosts
  become: true
  roles:
    - { role: ap_labs.freebsd_provisioning.bastille, tags: [bastille] }

# Execution:
ansible-playbook -v --diff -i inventory/jail-hosts.yml --tags bootstrap --tags bastille playbook.yml
```

### CLI Reference

To inspect the full argument specification, including nested schemas, choices, and usage examples, run:

```sh
ansible-doc -t role ap_labs.freebsd_provisioning.bastille
```
<!-- END_ANSIBLE_DOCS -->

## Notes

Included is a simple helper script that aims to simplify the process of creating clone jails that potentially use dashes in their names, which the `/usr/share/examples/jails/jib` script employed by Bastille when first creating a jail does not allow.

Additionally, this helper script, installed at the `{{ bastille_ops_path }}/deployments/scripts/create-bastille-jail.s` path, performs the following actions for the target jail:

* Attaches it to the provided network bridge.
* Bootstraps the Bastille templates repository defined by the `bastille_templates_repository` variable.
* Applies the requested template to the jail.
* Copies any requested tree of files into the jail.
* Applies any requested tags to the jail.
