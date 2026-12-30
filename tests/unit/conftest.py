import shutil
from pathlib import Path

import pytest


@pytest.fixture(scope="session", autouse=True)
def sandbox(tmp_path_factory):
    original = Path.cwd()
    root = tmp_path_factory.mktemp("workspace")
    shutil.copytree(original / "data", root / "data")
    with pytest.MonkeyPatch.context() as patch:
        patch.chdir(root)
        for key in ("DATABASE_URL", "OPIK_API_KEY", "OPENROUTER_API_KEY"):
            patch.delenv(key, raising=False)
        yield
