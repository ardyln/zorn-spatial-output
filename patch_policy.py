#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""Add Xiaomi's "spatial output" mixPort (AUDIO_OUTPUT_FLAG_SPATIALIZER) and its routes to the
ROM's audio policy, copying them from the stock QSSI policy that ships on the same device.

usage: patch_policy.py ROM_POLICY.xml QSSI_POLICY.xml OUT.xml
"""
import re
import sys
import xml.etree.ElementTree as ET


def routes(text):
    out = []
    for m in re.finditer(r"<route\b[^>]*>", text, re.S):
        tag = m.group(0)
        sink = re.search(r'sink="([^"]+)"', tag)
        srcs = re.search(r'sources="([^"]+)"', tag)
        if sink and srcs:
            out.append((m.start(), m.end(), sink.group(1), srcs.group(1), tag))
    return out


def main(rom_path, qssi_path, out_path):
    rom, qssi = open(rom_path).read(), open(qssi_path).read()
    if "AUDIO_OUTPUT_FLAG_SPATIALIZER" in rom:
        sys.exit("ROM policy already has a spatializer output - nothing to do")
    m = re.search(r'<mixPort name="spatial output".*?</mixPort>\n', qssi, re.S)
    if not m:
        sys.exit("no 'spatial output' mixPort in the QSSI policy")
    port = "                " + m.group(0).lstrip()
    sinks = [s for _, _, s, srcs, _ in routes(qssi) if "spatial output" in srcs.split(",")]

    anchor = re.search(r'(<mixPort name="deep_buffer".*?</mixPort>\n)', rom, re.S)
    if not anchor:
        sys.exit("no deep_buffer mixPort to anchor on in the ROM policy")
    rom = rom[:anchor.end()] + port + rom[anchor.end():]

    added = []
    for start, end, sink, srcs, tag in reversed(routes(rom)):
        if sink in sinks and "spatial output" not in srcs.split(","):
            rom = rom[:start] + tag.replace(f'sources="{srcs}"', f'sources="{srcs},spatial output"') + rom[end:]
            added.append(sink)

    open(out_path, "w").write(rom)
    ET.parse(out_path)  # must still be valid XML
    print("spatial output added; routes:", ", ".join(sorted(added)))
    missing = sorted(set(sinks) - set(added))
    if missing:
        print("not present in ROM policy (skipped):", ", ".join(missing))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
