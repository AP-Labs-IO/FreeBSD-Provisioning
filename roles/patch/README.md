Patch
=====

Applies FreeBSD security and errata updates using `freebsd-update(8)` on FreeBSD 14 and earlier, or `pkg(8)` (`FreeBSD-base`) on FreeBSD 15 and newer, rebooting when updates are applied.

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

None.

Dependencies
------------

None.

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

- name: Patch Operating System
  hosts: all
  roles:
    - { role: ap_labs.freebsd_provisioning.patch, tags: [patch] }
```

Execution
---------

Run the orchestration playbook against your target inventory environment:

```sh
ansible-playbook -v --diff -i inventory/$env.yml --tags bootstrap --tags patch playbook.yml
```
