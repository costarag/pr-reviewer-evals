import importlib
import pkgutil


def load_all_diffs():
    """Dynamically discover and load all diff modules.

    Returns a list of dicts with keys: name, diff, ground_truth.
    """
    diffs = []
    package = importlib.import_module("diffs")
    for importer, modname, ispkg in pkgutil.iter_modules(package.__path__):
        if modname.startswith("__"):
            continue
        module = importlib.import_module(f"diffs.{modname}")
        if hasattr(module, "DIFF") and hasattr(module, "GROUND_TRUTH"):
            diffs.append({
                "name": modname,
                "diff": module.DIFF,
                "ground_truth": module.GROUND_TRUTH,
            })
    diffs.sort(key=lambda d: d["name"])
    return diffs
