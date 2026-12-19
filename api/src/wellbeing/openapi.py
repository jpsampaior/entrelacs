import json
import sys

from pydantic import SecretStr

from wellbeing.config import Settings
from wellbeing.main import create_app


def main() -> None:
    # The schema does not depend on configuration, so no environment is needed.
    settings = Settings(
        database_url="postgresql+psycopg://unused", jwt_secret=SecretStr("x" * 32)
    )
    schema = create_app(settings).openapi()
    sys.stdout.write(json.dumps(schema, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
