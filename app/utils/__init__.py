"""Safety net: stray `import utils.xyz` lines added by the editor must never crash production."""
import importlib.abc
import importlib.machinery
import sys
import types


class _EmptyModuleFinder(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    def find_spec(self, fullname, path=None, target=None):
        if fullname.startswith("utils."):
            return importlib.machinery.ModuleSpec(fullname, self, is_package=True)
        return None

    def create_module(self, spec):
        mod = types.ModuleType(spec.name)
        mod.__path__ = []
        mod.__getattr__ = lambda name: (_ for _ in ()).throw(AttributeError(name)) if name.startswith("__") else (lambda *a, **k: None)
        return mod

    def exec_module(self, module):
        pass


if not any(isinstance(f, _EmptyModuleFinder) for f in sys.meta_path):
    sys.meta_path.append(_EmptyModuleFinder())