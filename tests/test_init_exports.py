import importlib


def test_init_has_version() -> None:
    if 'yamllintci':
        mod = importlib.import_module('yamllintci')
        assert hasattr(mod, '__version__')
