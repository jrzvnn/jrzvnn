"""Animate a seven-segment trail along the contribution calendar's head route."""
import re
import xml.etree.ElementTree as ET
from pathlib import Path

SVG = "http://www.w3.org/2000/svg"
ET.register_namespace("", SVG)
STEP_MS = 140  # About eight frames per square at 60 Hz.
DARK = ("#effff8", "#a1ffcf", "#62f6ac", "#39e991", "#22cf85", "#14ad82", "#108672")
LIGHT = ("#033735", "#06564c", "#087464", "#08917a", "#11aa8c", "#32bd97", "#60d6a8")


def style(path, dark):
    tree = ET.parse(path)
    root = tree.getroot()
    sheet = root.find(f"{{{SVG}}}style")
    segments = [node for node in root if "s" in node.get("class", "").split()]
    css = sheet.text if sheet is not None else ""
    duration = re.search(r"\.s\{[^}]*animation:[^}]*?(\d+)ms", css)
    if not segments or not duration or "@keyframes s0{" not in css:
        raise ValueError(f"Unexpected snake SVG structure in {path}")

    # The pinned generator advances one grid square per 100 ms before rescaling.
    loop_ms = round(int(duration[1]) * STEP_MS / 100)
    for node in segments:
        root.remove(node)

    sheet.text += f"""
.c,.s{{animation-duration:{loop_ms}ms}}
.u{{display:none}}
@media (prefers-reduced-motion:reduce){{
  .c{{animation:none!important}}
  .s{{display:none}}
}}
"""
    if dark:
        sheet.text += ":root{--c1:#0e4429;--c2:#006d32;--c3:#26a641;--c4:#39d353}"

    # Draw the head last. Negative delays start the tail on the previous lap.
    colors = DARK if dark else LIGHT
    for i in reversed(range(len(colors))):
        ET.SubElement(root, f"{{{SVG}}}rect", {
            "class": f"s s{i}", "x": "2", "y": "2",
            "width": "12", "height": "12", "rx": "3",
        })
        delay = i * STEP_MS - loop_ms
        sheet.text += (f".s.s{i}{{fill:{colors[i]};animation-name:s0;"
                       f"animation-delay:{delay:.3f}ms}}\n")

    # Replace the container-owned file in the runner-owned output directory.
    styled = path.with_suffix(".tmp")
    tree.write(styled, encoding="utf-8")
    styled.replace(path)


if __name__ == "__main__":
    style(Path("dist/github-snake.svg"), dark=False)
    style(Path("dist/github-snake-dark.svg"), dark=True)
