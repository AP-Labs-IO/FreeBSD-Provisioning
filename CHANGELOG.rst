============================================
Ap\_Labs.Freebsd\_Provisioning Release Notes
============================================

.. contents:: Topics

v1.5.0
======

Release Summary
---------------

This release updates the ``bastille`` helper script for Bastille 1.5 syntax, introduces new base loader and early ``rc(8)`` configurations across several roles, adds extra kernel tunables support to the ``network`` role, enables post-boot filesystem expansion in ``vm_bhyve``, and standardizes task tags and role documentation.

Minor Changes
-------------

- bastille - Added a base loader settings task (``loader``, ``settings``, ``base``, ``config``) and corresponding ``Reboot`` handler to enable resource accounting and limits via ``kern.racct.enable=1`` in ``/boot/loader.conf``.
- bastille - Updated the optional jail creation helper script template (``create-jail.sh.j2``) to use ``--mac static`` instead of ``--static-mac`` to align with Bastille 1.5 syntax (requires Bastille 1.5 or newer if the helper script is used).
- boot - Added a base early ``rc(8)`` settings task to configure the system crash dump device (``dumpdev``) via the new ``boot_crash_dump_device`` variable (defaulting to ``AUTO``).
- network - Added support for configuring custom ``sysctl(8)`` parameters via the new ``network_extra_kernel_tunables`` variable, supporting optional ``min_version`` filtering and human-readable descriptions.
- network - Standardized task names and tags across loader settings and base kernel tunables tasks while preserving legacy tags (such as ``runtime``) for backwards compatibility.
- nfs_client, nfs_server, runtime, zfs - Clarified role descriptions and ``argument_specs.yml`` metadata by removing ambiguous ``runtime`` phrasing from kernel tunable descriptions and omitting examples from deprecated variables.
- vm_bhyve - Configured post-boot filesystem expansion by enabling ``growfs_postboot_enable`` and disabling automatic swap partition creation (``growfs_swap_size=0``).
- vm_bhyve - Expanded task tags on kernel module loading and PCI passthrough reservation tasks while preserving existing tags for backwards compatibility.
- zfs - Added a base early ``rc(8)`` settings task to ensure ``zfs_enable`` is explicitly set to ``"YES"``, reordered loader settings tasks, and standardized tags while retaining legacy tags for backwards compatibility.

Deprecated Features
-------------------

- boot - Deprecated ``boot_extra_rc_settings`` in favor of ``boot_extra_early_rc_settings`` for clearer nomenclature; existing configurations using ``boot_extra_rc_settings`` continue to work seamlessly.

v1.4.2
======

Release Summary
---------------

Minor documentation improvements.

Minor Changes
-------------

- Documentation - Improved and harmonized collection description across Ansible Galaxy and README.md.

v1.4.1
======

Release Summary
---------------

Minor documentation improvements.

Minor Changes
-------------

- bootstrap - Update and correct documentation describing SSH public key file dependencies.

v1.4.0
======

Release Summary
---------------

Makes the root SSH public key path configurable during node bootstrapping, standardizes the ``smartd(8)`` alert recipient variable name, and refines argument specification defaults and ``path`` type definitions across roles.

Minor Changes
-------------

- bootstrap - Introduce ``bootstrap_root_ssh_key_pubfile`` (defaulting to ``keys/root_ed25519.pub`` relative to the consuming project's ``files`` directory) to allow customizing the root SSH public key path.
- monitoring - Introduce ``monitoring_smartd_alerts_recipient`` as the standardized replacement for ``monitoring_smartd_alert_recipient``, falling back automatically to the legacy variable when defined.

Deprecated Features
-------------------

- monitoring - ``monitoring_smartd_alert_recipient`` is deprecated in favor of ``monitoring_smartd_alerts_recipient`` and will be removed in a future major release.

Bugfixes
--------

- Align ``type: path`` declarations and descriptions in ``meta/argument_specs.yml`` so only actual filesystem paths are typed and documented as paths.
- Remove leftover ``default`` entries from deprecated variables in ``meta/argument_specs.yml`` so fallback behavior works as intended.

v1.3.0
======

Release Summary
---------------

Extends ``min_version`` release gating across all user-supplied loader, rc, and kernel tunable options, standardizes runtime kernel tunable variable naming, and introduces structured, composable task tags while preserving legacy tag compatibility.

Minor Changes
-------------

- boot, nfs_client, nfs_server, runtime, zfs - Add optional ``min_version`` release constraints to all ``*_extra_loader_settings``, ``*_extra_rc_settings``, and ``*_extra_kernel_tunables`` dictionary items so version-specific settings are skipped cleanly on older FreeBSD releases.
- boot, nfs_client, nfs_server, runtime, zfs - Standardize task tags around composable subsystem/scope combinations (``[loader, settings, base]``, ``[loader, settings, extra]``, ``[rc, settings, base]``, ``[rc, settings, extra]``, ``[kernel, tunables, base]``, and ``[kernel, tunables, extra]``) while retaining legacy tags (``config``, ``boot-time``, and ``runtime``) for backward compatibility.
- nfs_client, nfs_server, runtime, zfs - Introduce ``*_extra_kernel_tunables`` variables as the standardized replacements for ``*_extra_kernel_settings``, falling back automatically to the legacy variable names when defined.

Deprecated Features
-------------------

- boot, nfs_client, nfs_server, runtime, zfs - Legacy task tags ``config``, ``boot-time``, and ``runtime`` are deprecated in favor of the new composable ``loader``/``rc``/``kernel`` and ``settings``/``tunables`` tags.
- nfs_client, nfs_server, runtime, zfs - ``*_extra_kernel_settings`` variables are deprecated in favor of ``*_extra_kernel_tunables`` and will be removed in a future major release.

v1.2.0
======

Release Summary
---------------

Adds version-gated runtime ``sysctl(8)`` filtering to the ``runtime`` role and restricts unprivileged kernel environment access on FreeBSD 15.2 and newer.

Minor Changes
-------------

- runtime - Restrict unprivileged kernel environment reads via the ``security.bsd.unprivileged_kenv_read`` ``sysctl(8)`` tunable introduced in FreeBSD 15.2.
- runtime - Support optional ``min_version`` constraints on security ``sysctl(8)`` tunables so newer kernel parameters are applied only on compatible FreeBSD releases.

v1.1.0
======

Release Summary
---------------

Introduces a domain-specific Jinja2 filter plugin for role script installation paths, fine-grained argument specification ``no_log`` handling, resilient tag filtering for role setup tasks, and minor documentation and bug fixes.

Minor Changes
-------------

- Add the ``ap_labs.freebsd_provisioning.installation_path`` Jinja2 filter plugin to standardize script installation paths under ``localbase``, make the collection namespace internal, and support collection-wide customization via ``freebsd_provisioning_installation_directory``.
- Apply fine-grained ``no_log: true`` attributes directly to sensitive options in ``meta/argument_specs.yml`` instead of relying solely on coarse task-level logging suppression.
- Tag role-critical initialization tasks (such as ``localbase`` fact gathering and installation path setup) with ``always`` so targeted ``--tags`` runs execute reliably without missing prerequisites.

Bugfixes
--------

- Defer evaluation of ``bastille_prefix`` until after ``localbase`` facts are gathered to prevent early argument validation failures.
- Various minor documentation updates and fixes across collection roles.

New Plugins
-----------

Filter
~~~~~~

- ap_labs.freebsd_provisioning.installation_path - Compute the installation path for role\-bundled scripts.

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
