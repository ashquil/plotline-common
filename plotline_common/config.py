"""Customer configuration loading, shared by all Plotline services."""

import logging
from pathlib import Path

import yaml

log = logging.getLogger(__name__)

CONFIG_ROOT = Path("/etc/plotline/customers")


def load_customer_config(customer_id: str) -> dict:
    path = CONFIG_ROOT / f"{customer_id}.yaml"
    try:
        with open(path) as f:
            config = yaml.safe_load(f)
    except (OSError, yaml.YAMLError) as exc:
        log.error("could not load customer config for %s: file missing or malformed", customer_id)
        raise RuntimeError("could not load customer config: file missing or malformed") from exc
    if "org_id" not in config:
        raise ValueError("customer config rejected: org_id is a required field")
    return config


def export_schedules(config: dict) -> list[str]:
    schedules = config.get("exports", {}).get("schedules", {})
    return [name for name, enabled in schedules.items() if enabled]
