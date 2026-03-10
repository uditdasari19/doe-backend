from typing import Dict

def validate_config(config: Dict) -> None:
    """
    Validate the configuration to ensure that either 'include' or 'exclude' exists,
    but not both at the same time.
    """
    if "include" in config and "exclude" in config:
        raise ValueError("Config should not contain both 'include' and 'exclude'. Only one should exist.")
    elif "include" not in config and "exclude" not in config:
        raise ValueError("Config must contain either 'include' or 'exclude'.")
