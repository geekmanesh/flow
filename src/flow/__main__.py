"""Allow ``python -m flow`` and frozen desktop builds to launch the app."""

from flow.main import main

if __name__ == "__main__":
    main()
