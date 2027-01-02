"""Apply a compact, theme-aware style to Platane/snk's generated calendars."""
from pathlib import Path
import xml.etree.ElementTree as ET

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)


def style(path, dark):
    tree = ET.parse(path)
    root = tree.getroot()
    sheet = root.find(f"{{{SVG}}}style")
    segments = root.findall(f"{{{SVG}}}rect[@class='s s0']")
    if sheet is None or not segments:
        raise ValueError(f"Unexpected snake SVG structure in {path}")

    # Keep the generated route and cell timings in sync, without the bottom tally.
    palette = ("#e9fff4", "#83ffc4", "#35e991", "#16a085") if dark else (
        "#042f2e", "#095653", "#00796b", "#10a88e"
    )
    sheet.text += """
.c,.s{animation-duration:16s}
.u{display:none}
@media (prefers-reduced-motion:reduce){.c,.s{animation:none!important}}
"""
    for index, color in enumerate(palette):
        sheet.text += f".s.s{index}{{fill:{color}}}\n"
    if dark:
        sheet.text += ":root{--c1:#0e4429;--c2:#006d32;--c3:#26a641;--c4:#39d353}"
    # The generator container owns the original file. Replace it in the
    # runner-owned directory without requiring write access to the original.
    styled = path.with_suffix(".tmp")
    tree.write(styled, encoding="utf-8")
    styled.replace(path)


if __name__ == "__main__":
    style(Path("dist/github-snake.svg"), dark=False)
    style(Path("dist/github-snake-dark.svg"), dark=True)
