# Install the package #

`diskcache_configurable` is available for [pypi](https://pypi.org/project/diskcache_configurable/)
and can hence be installed with [pip](https://pypi.org/project/pip) or
[poetry](https://python-poetry.org). The package is not available on
[conda](https://docs.conda.io/en/latest/).

If you don't want to wait for a release and prefer to try the develop version, then you
can install from our repo.

=== "Windows"
    ```python
    # From pypi with pip:
    py -m pip install -U diskcache_configurable

    # From pypi with poetry:
    poetry add diskcache_configurable

    # From the repo with pip:
    py -m pip install "diskcache_configurable @ git+https://github.com/StockwatchDev/diskcache_configurable@develop"

    # From the repo with poetry:
    poetry add git+https://github.com/StockwatchDev/diskcache_configurable#develop
    ```

=== "Linux"
    ```python
    # From pypi with pip:
    python -m pip install -U diskcache_configurable

    # From pypi with poetry:
    poetry add diskcache_configurable

    # From the repo with pip:
    python -m pip install "diskcache_configurable @ git+https://github.com/StockwatchDev/diskcache_configurable@develop"

    # From the repo with poetry:
    poetry add git+https://github.com/StockwatchDev/diskcache_configurable#develop
    ```

We have direct dependencies on the following package(s):

- [diskcache](https://pypi.org/project/diskcache/), version 5.6.3 or newer, below 6.
- [application_settings](https://pypi.org/project/application_settings/)
- [pydantic](https://pypi.org/project/pydantic/)

`diskcache` reads cached values with `pickle`, so whoever can write in the folder of a cache can run code in your
application ([CVE-2025-69872](https://nvd.nist.gov/vuln/detail/CVE-2025-69872), not fixed in `diskcache`). Only use a
folder that nobody but your application can write to.
