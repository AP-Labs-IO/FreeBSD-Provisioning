# Users

Creates and configures user accounts, groups, supplementary group memberships, user shell configuration files, SSH authorized keys, `pw.conf(5)` ID bounds, and `dma(8)` smarthost mail forwarding.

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

Users & groups management, SSH keys, dotfiles, and dma(8) mail forwarding.

| Variable | Type | Required | Default | Description |
| :--- | :--- | :---: | :--- | :--- |
| `users_sensitive_logging_disabled` | `bool` | no | `true` | Disable output logging for tasks handling sensitive information. |
| `users_home_prefix` | `path` | no | `/home` | Base directory prefix where user home directories are created by default. |
| `users_accounts[]` | `list` of `dict` | no | `[]` | List of user accounts to create and configure. |
| `users_accounts[].name` | `str` | **yes** | — | Login username. |
| `users_accounts[].uid` | `int` | no | — | User ID. Defaults to the next available UID if not specified. |
| `users_accounts[].comment` | `str` | **yes** | — | Full name / GECOS comment of the account. |
| `users_accounts[].shell` | `path` | no | `/bin/sh` | Full path of the account's login shell. |
| `users_accounts[].password` | `str` | **yes** | — | Plaintext or vault-encrypted password of the account. |
| `users_accounts[].salt` | `str` | **yes** | — | Plaintext password salt used for the hashing of the account's `users_accounts[].password`. |
| `users_accounts[].home` | `path` | no | — | Custom home directory path. Set to `/nonexistent` for service accounts. Defaults to `<users_home_prefix>/<name>` if not specified. |
| `users_accounts[].key_type` | `str` | no | — | SSH public key type matching the `files/keys/<name>_<key_type>.pub` pattern. |
| `users_groups[]` | `list` of `dict` | no | `[]` | List of UNIX groups to create. |
| `users_groups[].name` | `str` | **yes** | — | Group name. |
| `users_groups[].gid` | `int` | no | — | Group ID. Defaults to the next available GID if not specified. |
| `users_extra_group_memberships[]` | `list` of `dict` | no | `[]` | List of supplementary group assignments for users. |
| `users_extra_group_memberships[].user` | `str` | **yes** | — | Target username. |
| `users_extra_group_memberships[].groups` | `list` of `str` | **yes** | — | List of supplementary groups to append to the user. |
| `users_shell_config_files[]` | `list` of `dict` | no | `[]` | List of shell configuration files to install for `users_accounts`. |
| `users_shell_config_files[].src` | `str` | **yes** | — | Relative path within the project's `files/shell` directory. |
| `users_shell_config_files[].dest` | `str` | no | — | Destination relative filename without the leading dot. Defaults to the `users_shell_config_files[].src` value if not specified. |
| `users_minuid` | `int` | no | `1000` | Minimum UID for `pw`(8) (`minuid` in `/etc/pw.conf`). |
| `users_maxuid` | `int` | no | `9999` | Maximum UID for `pw`(8) (`maxuid` in `/etc/pw.conf`). |
| `users_mingid` | `int` | no | `1000` | Minimum GID for `pw`(8) (`mingid` in `/etc/pw.conf`). |
| `users_maxgid` | `int` | no | `9999` | Maximum GID for `pw`(8) (`maxgid` in `/etc/pw.conf`). |
| `users_mail_forwarding_enabled` | `bool` | no | `true` | Disable `sendmail`(8) and configure `dma`(8) for outbound smarthost mail forwarding. |
| `users_smarthost_hostname` | `str` | no | — | FQDN of the outbound SMTP smarthost for `dma`(8) (required when `users_mail_forwarding_enabled` is true). |
| `users_smarthost_port` | `int` | no | — | TCP port of the outbound SMTP smarthost for `dma`(8) (required when `users_mail_forwarding_enabled` is true). |
| `users_smarthost_username` | `str` | no | — | Authentication username and masquerade address for `dma`(8) (required when `users_mail_forwarding_enabled` is true). |
| `users_smarthost_password` | `str` | no | — | Authentication password for `users_smarthost_username` (required when `users_mail_forwarding_enabled` is true). |
| `users_mail_aliases[]` | `list` of `dict` | no | `[]` | List of local mail aliases added to `/etc/mail/aliases`. |
| `users_mail_aliases[].user` | `str` | **yes** | — | Local username or alias key. |
| `users_mail_aliases[].email` | `str` | **yes** | — | Destination email address. |

#### Example Usage

```yaml
# Inventory (e.g. inventory/host_vars/nas.yml):
---
users_accounts:
  - name: alice
    comment: Alice Jones
    password: !vault |
      $ANSIBLE_VAULT;1.1;AES256
      65653663656334356636396431313037343931613932656164353038333833383735313939303436
      6664613932366161323436326432326664353735653133370a353238666339353833343233633761
      61323065346637346235323835383336653563333266343962636463643639343138316264336134
      3134646133656462350a323137313964373537646437373266363063326335363962353561656533
      6466
    salt: replace-with-a-random-password-salt
  - name: john
    uid: 1002
    comment: John Doe
    password: "{{ john_password }}"
    salt: replace-with-a-random-password-salt
    home: /mnt/data/john
    shell: /usr/local/bin/bash
    key_type: ed25519

users_groups:
  - name: operators
    gid: 2001
  - name: nas

users_extra_group_memberships:
  - user: alice
    groups:
      - nas
  - user: john
    groups:
      - operators
      - nas

users_shell_config_files:
  - src: bash_profile
  - src: bash_profile.prod
    dest: bash_profile.group

users_smarthost_hostname: smtp.example.com
users_smarthost_port: 587
users_smarthost_username: mail-account
users_smarthost_password: "{{ vault_users_smarthost_password }}"

users_mail_aliases:
  - user: root
    email: ops@example.com

# Playbook (e.g. playbook.yml):
---
- name: Bootstrap Nodes
  hosts: nas
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

- name: Create And Configure Users & Groups
  hosts: nas
  become: true
  roles:
    - { role: ap_labs.freebsd_provisioning.users, tags: [users] }

# Execution:
ansible-playbook -v --diff -i inventory/nas.yml --tags bootstrap --tags users playbook.yml
```

### CLI Reference

To inspect the full argument specification, including nested schemas, choices, and usage examples, run:

```sh
ansible-doc -t role ap_labs.freebsd_provisioning.users
```
<!-- END_ANSIBLE_DOCS -->
