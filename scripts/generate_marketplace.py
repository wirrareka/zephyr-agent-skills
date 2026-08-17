#!/usr/bin/env python3
"""Generate .claude-plugin/marketplace.json for Claude Code.

Schema follows https://code.claude.com/docs/en/plugin-marketplaces:
- ``owner`` is an object (``{"name": ...}``), not a string
- ``plugins`` is an array of ``{"name", "source"}`` entries
- ``source`` paths start with ``./`` and resolve relative to the marketplace
  root (the repo root, i.e. the directory containing ``.claude-plugin/``),
  NOT relative to ``.claude-plugin/marketplace.json`` itself.
"""
import json
from pathlib import Path

MARKETPLACE_NAME = "zephyr-agent-skills"
MARKETPLACE_OWNER = "beriberikix"
MARKETPLACE_VERSION = "1.0.0"
MARKETPLACE_DESCRIPTION = (
    "A registry of professional, agent-ready skills for building with Zephyr RTOS."
)


def generate_marketplace():
    # Define paths
    repo_root = Path(__file__).parent.parent
    skills_dir = repo_root / "skills"
    output_dir = repo_root / ".claude-plugin"
    output_file = output_dir / "marketplace.json"

    # Ensure output directory exists
    output_dir.mkdir(exist_ok=True)

    # Root/umbrella plugin: repo root has a ``skills/`` directory, so Claude Code
    # loads every ``skills/<name>/SKILL.md`` as a skill of this one plugin.
    plugins = [{"name": "zephyr-skills", "source": "./"}]

    # Scan for valid skills. Each is also exposed as a standalone single-skill
    # plugin (root-level SKILL.md is loaded as one skill when there is no
    # ``skills/`` directory inside the plugin root).
    if skills_dir.exists():
        # Sort for deterministic output across filesystems/OS.
        for item in sorted(skills_dir.iterdir(), key=lambda p: p.name):
            if item.is_dir() and (item / "SKILL.md").exists():
                skill_name = item.name
                plugins.append(
                    {"name": skill_name, "source": f"./skills/{skill_name}"}
                )

    marketplace = {
        "name": MARKETPLACE_NAME,
        "owner": {"name": MARKETPLACE_OWNER},
        "version": MARKETPLACE_VERSION,
        "description": MARKETPLACE_DESCRIPTION,
        "plugins": plugins,
    }

    # Write JSON file
    with open(output_file, "w") as f:
        json.dump(marketplace, f, indent=2)
        f.write("\n")  # Add trailing newline

    print(f"Generated marketplace.json at {output_file}")
    print(f"Total plugins: {len(plugins)}")


if __name__ == "__main__":
    generate_marketplace()
