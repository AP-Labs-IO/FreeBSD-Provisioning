#!/usr/bin/env python3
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

"""Generate role README tables and sync meta/main.yml from meta/argument_specs.yml."""

from __future__ import annotations

import json
from pathlib import Path
import re
import yaml

COLLECTION_FQCN = "ap_labs.freebsd_provisioning"
ROLES_DIR = Path(__file__).resolve().parent.parent / "roles"
START_MARKER = "<!-- BEGIN_ANSIBLE_DOCS -->"
END_MARKER = "<!-- END_ANSIBLE_DOCS -->"

META_MAIN_TEMPLATE = """\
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
---
galaxy_info:
  author: Juan Manuel Palacios Plaza
  description: {description}
  license: Apache-2.0
  min_ansible_version: "2.19.0"
  platforms:
    - name: FreeBSD
      versions:
        - all

dependencies: []
"""


def plain_text(text: str | list[str]) -> str:
    """Strip Ansible documentation markup (C, O, M, V) into plain text."""
    if isinstance(text, list):
        text = " ".join(part.strip() for part in text)
    text = " ".join(text.split())
    text = re.sub(r"C\(([^)]+)\)\((\d+)\)", r"\1(\2)", text)
    text = re.sub(r"[COMV]\(([^)]+)\)", r"\1", text)
    return text


def clean_markup(text: str | list[str]) -> str:
    """Convert Ansible documentation markup (C, O, M, V) into clean Markdown."""
    if isinstance(text, list):
        text = " ".join(part.strip() for part in text)
    text = " ".join(text.split())
    text = re.sub(r"C\(([^)]+)\)\((\d+)\)", r"`\1`(\2)", text)
    text = re.sub(r"[COMV]\(([^)]+)\)", r"`\1`", text)
    return text.replace("|", "\\|")


def format_type(spec: dict) -> str:
    """Format type and elements metadata cleanly."""
    opt_type = spec.get("type", "str")
    if opt_type == "list" and "elements" in spec:
        return f"`list` of `{spec['elements']}`"
    return f"`{opt_type}`"


def format_default(spec: dict) -> str:
    """Format default values and choices cleanly for Markdown table cells."""
    parts = []
    if "default" in spec:
        val = spec["default"]
        if val == "":
            parts.append('`""`')
        elif isinstance(val, (dict, list)):
            parts.append(f"`{json.dumps(val)}`")
        elif isinstance(val, bool):
            parts.append(f"`{str(val).lower()}`")
        else:
            parts.append(f"`{val}`")
    if "choices" in spec:
        choices = ", ".join(f"`{c}`" for c in spec["choices"])
        parts.append(f"*(choices: {choices})*")
    return " ".join(parts) if parts else "—"


def flatten_options(
    options: dict, prefix: str = ""
) -> list[tuple[str, str, str, str, str]]:
    """Flatten top-level and nested dict/list options into Markdown table rows."""
    rows = []
    for name, spec in options.items():
        display_name = f"{prefix}{name}"
        opt_type = spec.get("type", "str")
        if opt_type == "list" and spec.get("elements") == "dict" and "options" in spec:
            label = f"`{display_name}[]`"
            child_prefix = f"{display_name}[]."
        elif opt_type == "dict" and "options" in spec:
            label = f"`{display_name}`"
            child_prefix = f"{display_name}."
        else:
            label = f"`{display_name}`"
            child_prefix = ""

        required = "**yes**" if spec.get("required", False) else "no"
        rows.append(
            (
                label,
                format_type(spec),
                required,
                format_default(spec),
                clean_markup(spec.get("description", "")),
            )
        )

        if "options" in spec:
            rows.extend(flatten_options(spec["options"], prefix=child_prefix))
    return rows


def render_role_docs(role_name: str, spec_data: dict) -> str:
    """Render the complete Markdown block for all entrypoints of a role."""
    entry_points = spec_data.get("argument_specs", {})
    lines: list[str] = [START_MARKER]

    for ep_name, ep_spec in entry_points.items():
        lines.append(f"### Entrypoint: `{ep_name}`")
        lines.append("")
        if "short_description" in ep_spec:
            lines.append(f"{clean_markup(ep_spec['short_description'])}.")
            lines.append("")

        options = ep_spec.get("options") or {}
        if options:
            lines.extend(
                [
                    "| Variable | Type | Required | Default | Description |",
                    "| :--- | :--- | :---: | :--- | :--- |",
                ]
            )
            for var_col, type_col, req_col, def_col, desc_col in flatten_options(options):
                lines.append(
                    f"| {var_col} | {type_col} | {req_col} | {def_col} | {desc_col} |"
                )

        else:
            lines.append("This role entrypoint takes no input variables.")
        lines.append("")

        examples = ep_spec.get("examples") or {}
        if examples:
            lines.append("#### Example Usage")
            lines.append("")
            lines.append("```yaml")
            if isinstance(examples, str):
                example_lines = examples.splitlines()
                while example_lines and not example_lines[0].strip():
                    example_lines.pop(0)
            else:
                example_lines = yaml.dump(examples).splitlines()
            lines.extend(example_lines)
            lines.append("```")
            lines.append("")

    lines.extend(
        [
            "### CLI Reference",
            "",
            "To inspect the full argument specification, including nested schemas, choices, and usage examples, run:",
            "",
            "```sh",
            f"ansible-doc -t role {COLLECTION_FQCN}.{role_name}",
            "```",
            END_MARKER,
        ]
    )
    return "\n".join(lines)


def update_readme(readme_path: Path, generated_block: str) -> bool:
    """Replace content between markers in README.md if present. Returns True if modified."""
    content = readme_path.read_text(encoding="utf-8")
    pattern = re.compile(
        rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}",
        re.DOTALL,
    )
    if not pattern.search(content):
        return False

    updated = pattern.sub(generated_block, content)
    if updated != content:
        readme_path.write_text(updated, encoding="utf-8")
        return True
    return False


def update_meta_main(meta_main_path: Path, spec_data: dict) -> bool:
    """Create or update roles/<role>/meta/main.yml from main.short_description."""
    main_spec = spec_data.get("argument_specs", {}).get("main", {})
    short_desc = plain_text(main_spec.get("short_description", ""))
    rendered = META_MAIN_TEMPLATE.format(description=short_desc)

    if meta_main_path.exists() and meta_main_path.read_text(encoding="utf-8") == rendered:
        return False

    meta_main_path.write_text(rendered, encoding="utf-8")
    return True


def main() -> None:
    changed = 0
    for role_dir in sorted(ROLES_DIR.iterdir()):
        if not role_dir.is_dir():
            continue
        spec_file = role_dir / "meta" / "argument_specs.yml"
        if not spec_file.exists():
            continue

        spec_data = yaml.safe_load(spec_file.read_text(encoding="utf-8"))

        meta_main_file = role_dir / "meta" / "main.yml"
        if update_meta_main(meta_main_file, spec_data):
            print(f"Updated {meta_main_file.relative_to(ROLES_DIR.parent)}")
            changed += 1

        readme_file = role_dir / "README.md"
        if readme_file.exists():
            rendered = render_role_docs(role_dir.name, spec_data)
            if update_readme(readme_file, rendered):
                print(f"Updated {readme_file.relative_to(ROLES_DIR.parent)}")
                changed += 1

    print(f"Done. {changed} file(s) updated.")


if __name__ == "__main__":
    main()
