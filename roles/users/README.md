Users
=====

Creates and configures user accounts, groups, supplementary group memberships, user shell configuration files, SSH authorized keys, `pw.conf(5)` ID bounds, and `dma(8)` smarthost mail forwarding.

Requirements
------------

* A supported release of FreeBSD (see [supported releases](https://www.freebsd.org/security/#sup)).
* An already bootstrapped FreeBSD environment, i.e.:
  * With a Python runtime.
  * With key-based SSH access.
  * A functional `become` setup.

The last set of requirements can be easily met by running the [`ap_labs.freebsd_provisioning.bootstrap`](../bootstrap/README.md) role as a precursor to this one.

Role Variables
--------------

| Variable                         | Default value    | Description                                    |
|----------------------------------|------------------|------------------------------------------------|
| users_sensitive_logging_disabled | true             | Disable logging of potentially sensitive data. |
| users_accounts                   | []               | See `users_accounts` below.                    |
| users_groups                     | []               | See `users_groups` below.                      |
| users_extra_group_memberships    | []               | See `users_extra_group_memberships` below.     |
| users_shell_config_files         | []               | See `users_shell_config_files` below.          |
| users_minuid                     | 1000             | Minimum user id used by `pw(8)`.               |
| users_maxuid                     | 9999             | Maximum user id used by `pw(8)`.               |
| users_mingid                     | 1000             | Minimum group id used by `pw(8)`.              |
| users_maxgid                     | 9999             | Maximum group id used by `pw(8)`.              |
| users_mail_forwarding_enabled    | true             | Enable forwarding of local mail via `dma(8)`.  |
| users_mail_aliases               | []               | See `users_mail_aliases` below.                |

Dependencies
------------

* Global variables provided by the consumer of the role:
  * `users_accounts`: List of dictionaries of users to create, with attributes:
    * `name`: The user's username.
    * `uid`: Optional UID of the user, defaulting to the next available UID.
    * `comment`: The user's full name.
    * `shell`: Optional full path to the chosen administrator's shell, defaulting to `/bin/sh`.
    * `password`: `ansible-vault` encrypted password for the user.
    * `salt`: Password salt in plain-text form.
    * `home`: Optional home path, defaulting to `/{{ users_home_prefix }}/{{ user.name }}`.
    * `key_type`: Optional SSH key type, defaulting to none.
  * `users_home_prefix`: Path prefix where user home directories are created by default.
  * `users_groups`: List of dictionaries of groups to create, with attributes:
    * `name`: The group's name.
    * `gid`: Optional GID of the group, defaulting to the next available GID.
  * `users_extra_group_memberships`: List of dictionaries of users extra group memberships, with attributes:
    * `user`: The user's username.
    * `groups`: List of groups the target user should be added to.
  * `users_shell_config_files`: List of dictionaries of shell configuration files to install for the target user, with attributes:
    * `src`: Path of the shell configuration file within the project's `files/shell` directory.
    * `dest`: Optional destination path of the shell configuration file within the target user's home directory, not including the leading `.`. Defaults to the corresponding `src` attribute of omitted.
  * `users_smarthost_hostname`: FQDN for the `dma(8)` `SMARTHOST`.
  * `users_smarthost_port`: TCP port of the `dma(8)` `SMARTHOST`.
  * `users_smarthost_username`: Username for the `dma(8)` `SMARTHOST`.
  * `users_smarthost_password`: Corresponding password for the `users_smarthost_username`.
  * `users_mail_aliases`: List of dictionaries of user mail aliases, with attributes:
    * `user`: The target user's username.
    * `email`: The email address to direct the user's mail.

Example Ansible Configuration
-----------------------------

```ini
[privilege_escalation]
become = true
```

Example Playbook
----------------

```yaml
---
- name: Bootstrap Nodes
  hosts: all
  become: false
  gather_facts: false
  vars: { ansible_user: root }
  roles:
    - { role: ap_labs.freebsd_provisioning.bootstrap, tags: [bootstrap] }

- name: Create And Configure Users & Groups
  hosts: all
  roles:
    - { role: ap_labs.freebsd_provisioning.users, tags: [users] }
```

Execution
---------

Run the orchestration playbook against your target inventory environment:

```sh
ansible-playbook -v --diff -i inventory/$env.yml --tags bootstrap --tags users playbook.yml
```
