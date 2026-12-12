============================================
Ap\_Labs.Freebsd\_Provisioning Release Notes
============================================

.. contents:: Topics

v1.0.4
======

Release Summary
---------------

Add auto-generated ``meta/main.yml`` information files.

Minor Changes
-------------

- All roles - Add auto-generated ``meta/main.yml`` information files.

v1.0.3
======

Release Summary
---------------

Documentation updates and minor bug fixes.

Minor Changes
-------------

- All roles - Add complete ``meta/argument_specs.yml`` specifications and auto-generated role variable documentation in ``README.md`` files.

Bugfixes
--------

- Various roles - Minor bug fixes and improvements.

v1.0.2
======

Release Summary
---------------

Bumped Ansible Galaxy tag.

v1.0.1
======

Release Summary
---------------

Updated collection instructions and improved the localbase_facts documentation.

v1.0.0
======

Release Summary
---------------

Initial public release of the ap_labs.freebsd_provisioning collection, providing modular roles for FreeBSD node bootstrapping, system tuning, storage (ZFS/NFS/Samba), networking, virtualization (bhyve/Bastille), and monitoring.

New Modules
-----------

- ap_labs.freebsd_provisioning.localbase_facts - Gather FreeBSD user.localbase sysctl as a fact.
