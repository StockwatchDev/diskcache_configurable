"""Keep an answer in a cache that is configured in a file, without a config class of your own.
To run this example: from the project root, call:
'poetry run python ./examples/1_standalone -c ./examples/1_standalone/config.toml'
and call it again, to see that the answer then comes from the cache.
"""

import sys

from main import main

sys.exit(main())
