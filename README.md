# diskcache_configurable - version develop (to become 0.1.0) #

[![Checked with mypy](http://www.mypy-lang.org/static/mypy_badge.svg)](http://mypy-lang.org/)
[![linting: pylint](https://img.shields.io/badge/linting-pylint-yellowgreen)](https://github.com/PyCQA/pylint)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Imports: isort](https://img.shields.io/badge/%20imports-isort-%231674b1?style=flat&labelColor=ef8336)](https://pycqa.github.io/isort/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

Facilitates file-based configuration of [`diskcache`](https://pypi.org/project/diskcache/) disk caches,
through the use of an [`application_settings`](https://github.com/StockwatchDev/application_settings) ConfigSection.

This package is under development and not yet released.

## Security ##

`diskcache` reads cached values with `pickle`, so whoever can write in the folder of a cache can run code in your
application ([CVE-2025-69872](https://nvd.nist.gov/vuln/detail/CVE-2025-69872), not fixed in `diskcache`). Only use a
folder that nobody but your application can write to.

To report a vulnerability, please read the
[security policy](https://github.com/StockwatchDev/diskcache_configurable/blob/develop/SECURITY.md).

## License ##

This project is licensed under the terms of the MIT license.
