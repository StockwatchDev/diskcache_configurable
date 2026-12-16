"""Serve a FastAPI application with a cache that is configured in a file.
To run this example: from the project root, call:
'poetry install --with dev' (installs fastapi and uvicorn) and then
'poetry run python ./examples/3_fastapi -c ./examples/3_fastapi/config.toml'
and open http://127.0.0.1:8000/square/7
"""

import config  # pylint: disable=unused-import  # isort: skip

import sys

from main import main

sys.exit(main())
