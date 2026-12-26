from importlib.metadata import version

from flow import __version__


def test_package_exposes_version() -> None:
    assert __version__ == version("flow")
    assert __version__
