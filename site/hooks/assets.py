"""Copia as imagens do projeto (docs/img) para o site na hora do build: uma fonte só."""

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def on_pre_build(config, **kwargs):
    shutil.copytree(ROOT / "docs/img", Path(config["docs_dir"]) / "assets/img", dirs_exist_ok=True)
