# Bootstrap

Installs Python, configures SSH hardening, creates the designated Ansible administrator user, configures latest `pkg(8)` repositories, and installs core shell packages and configuration files for the root user.

## Requirements

* A supported release of FreeBSD (see [supported releases](https://www.freebsd.org/security/#sup)).

## Role Variables

<!-- BEGIN_ANSIBLE_DOCS -->
### Entrypoint: `main`

Host bootstrapping for SSH key based Ansible management.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `bootstrap_root_ssh_key_pubfile` | `path` | no | `keys/root_ed25519.pub` | Path to root's SSH public key file within the project's `files` directory. |
| `bootstrap_use_latest_pkg_repository` | `bool` | no | `true` | Use the "latest" ports pkg repository. |
| `bootstrap_core_packages` | `list` of `str` | no | `["shells/bash", "shells/bash-completion", "shells/bash-completion-freebsd", "shells/bash-completion-zfs"]` | List of core packages to install during node bootstrapping. |
| `bootstrap_toor_shell` | `str` | no | — | Login shell for the `toor` user (defaults to `<localbase>/bin/bash`, with `localbase` being the local base directory of the target node, as determined by the `user.localbase` `sysctl`(8)). |
| `bootstrap_shell_config_files[]` | `list` of `dict` | no | `[]` | List of shell configuration files to install for the root account. |
| `bootstrap_shell_config_files[].src` | `path` | **yes** | — | Relative path within the project's `files/shell` directory. |
| `bootstrap_shell_config_files[].dest` | `str` | no | — | Destination relative filename without the leading dot. Defaults to the `bootstrap_shell_config_files[].src` value if not specified. |
| `bootstrap_ansible_user` | `dict` | **yes** | — | Dictionary defining the primary Ansible administrator user account. |
| `bootstrap_ansible_user.name` | `str` | **yes** | — | Username of the account. |
| `bootstrap_ansible_user.uid` | `int` | no | — | User ID. Defaults to the next available UID if not specified. |
| `bootstrap_ansible_user.comment` | `str` | **yes** | — | Full name / GECOS comment of the account. |
| `bootstrap_ansible_user.shell` | `path` | no | `/bin/sh` | Full path of the account's login shell. |
| `bootstrap_ansible_user.password` | `str` | **yes** | — | Plaintext or vault-encrypted password of the account. |
| `bootstrap_ansible_user.salt` | `str` | **yes** | — | Plaintext password salt used for the hashing of the account's `bootstrap_ansible_user.password`. |
| `bootstrap_ansible_user.key_type` | `str` | **yes** | — | SSH public key type matching the `files/keys/<name>_<key_type>.pub` pattern. |

#### Example Usage

```yaml
# Inventory (e.g. inventory/group_vars/all.yml):
---
bootstrap_ansible_user:
  name: ansible
  uid: 1001
  comment: Ansible Administrator
  shell: /usr/local/bin/bash
  password: !vault |
    $ANSIBLE_VAULT;1.1;AES256
    65653663656334356636396431313037343931613932656164353038333833383735313939303436
    6664613932366161323436326432326664353735653133370a353238666339353833343233633761
    61323065346637346235323835383336653563333266343962636463643639343138316264336134
    3134646133656462350a323137313964373537646437373266363063326335363962353561656533
    6466
  salt: replace-with-a-random-password-salt
  key_type: ed25519

bootstrap_shell_config_files:
  - src: bash_profile
  - src: bash_profile.prod
    dest: bash_profile.group

# Playbook (e.g. playbook.yml):
---
- name: Bootstrap Nodes
  hosts: all
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

# Execution:
ansible-playbook -v --diff -i inventory/all.yml --tags bootstrap playbook.yml
```

### CLI Reference

To inspect the full argument specification, including nested schemas, choices, and usage examples, run:

```sh
ansible-doc -t role ap_labs.freebsd_provisioning.bootstrap
```
<!-- END_ANSIBLE_DOCS -->

## Dependencies

* SSH public key for the root user located at the `files/<bootstrap_root_ssh_key_pubfile>` path.
* SSH public key for the Ansible administrator user located at the `files/keys/<bootstrap_ansible_user.name>_<bootstrap_ansible_user.key_type>.pub` path.
