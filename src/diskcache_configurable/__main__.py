"""Show what a config file gives: 'python -m diskcache_configurable -c config.toml'."""

from diskcache_configurable.diskcache_application_config import print_config_from_cli

if __name__ == "__main__":
    print_config_from_cli()
