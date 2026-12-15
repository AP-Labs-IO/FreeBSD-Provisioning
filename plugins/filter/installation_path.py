# Copyright 2026 Juan Manuel Palacios Plaza
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Jinja2 filter plugin to compute collection script installation paths."""

from __future__ import annotations

import os
from ansible.errors import AnsibleFilterError

DOCUMENTATION = r"""
---
name: installation_path
short_description: Compute the installation path for role-bundled scripts
version_added: "1.1.0"
author:
  - Juan Manuel Palacios Plaza (jmpalacios@gmail.com)
description:
  - Computes the full filesystem path under C(localbase) where a role installs its helper scripts.
  - Combines the C(localbase) prefix, the configurable installation subdirectory (defaulting to C(libexec)), the
    collection namespace (C(ap-labs)), and the role name.
options:
  _input:
    description: Base local prefix path (typically C(ansible_facts['localbase'])).
    type: path
    required: true
  role_name:
    description: Name of the role looking to install scripts.
    type: str
    required: true
  installation_directory:
    description: Subdirectory under C(localbase) where the collection tree is created.
    type: str
    default: libexec
"""

EXAMPLES = r"""
# Compute /usr/local/libexec/ap-labs/zfs with default directory:
- name: Compute ZFS scripts path
  ansible.builtin.set_fact:
    zfs_installation_path: "{{ ansible_facts['localbase'] | ap_labs.freebsd_provisioning.installation_path('zfs') }}"

# Compute /usr/local/share/ap-labs/monitoring with a custom directory:
- name: Compute monitoring scripts path
  ansible.builtin.set_fact:
    monitoring_installation_path: >-
      {{ ansible_facts['localbase'] | ap_labs.freebsd_provisioning.installation_path('monitoring', 'share') }}
"""

RETURN = r"""
_value:
  description: Normalized filesystem path for the role's script directory.
  type: path
  returned: always
  sample: /usr/local/libexec/ap-labs/zfs
"""

COLLECTION_NAMESPACE = "ap-labs"
DEFAULT_INSTALLATION_DIRECTORY = "libexec"


def installation_path(
    localbase: str,
    role_name: str,
    installation_directory: str | None = None,
) -> str:
    """Return <localbase>/<installation_directory>/ap-labs/<role_name>."""
    if not localbase or not isinstance(localbase, str):
        raise AnsibleFilterError("installation_path requires a non-empty localbase string")
    if not role_name or not isinstance(role_name, str):
        raise AnsibleFilterError("installation_path requires a non-empty role_name string")

    directory = installation_directory or DEFAULT_INSTALLATION_DIRECTORY
    if not isinstance(directory, str):
        raise AnsibleFilterError("installation_directory must be a string")

    return os.path.normpath(
        os.path.join(localbase, directory, COLLECTION_NAMESPACE, role_name)
    )


class FilterModule:
    """Ansible filter plugin registration."""

    def filters(self) -> dict:
        return {
            "installation_path": installation_path,
        }
