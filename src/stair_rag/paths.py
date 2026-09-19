from pathlib import Path


def repo_root() -> Path:
    here = Path(__file__).resolve()
    for parent in here.parents:
        if (parent / "data" / "playbooks").is_dir():
            return parent
    raise FileNotFoundError("Could not locate data/playbooks relative to the package.")


def data_dir() -> Path:
    return repo_root() / "data"


def demo_static_dir() -> Path:
    return repo_root() / "demo" / "static"
