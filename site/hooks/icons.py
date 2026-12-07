"""{{icon:material/nome}} vira o SVG do ícone do Material (herda a cor do texto)."""

import re
from pathlib import Path

import material

ICONS = Path(material.__file__).parent / "templates" / ".icons"
TOKEN = re.compile(r"\{\{icon:([a-z0-9/_-]+)\}\}")


def on_page_markdown(markdown, page, config, files):
    def sub(m):
        svg = (ICONS / f"{m.group(1)}.svg").read_text()
        return svg.replace("<svg ", '<svg class="dg-svg" aria-hidden="true" ', 1)

    return TOKEN.sub(sub, markdown)
