#!/usr/bin/env python3
"""Check the README structure, local asset links and SVG safety/syntax."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

root=Path(__file__).resolve().parents[1]
readme=(root/"README.md").read_text()
assert re.findall(r"^## (\d\d) / ",readme,re.M)==[f"{i:02d}" for i in range(1,15)], "Expected all 14 categories"
for label in ["Programming Languages","Operating Systems","Security Tools — Learning Interests","Development Environment"]:
    assert "### "+label in readme,label
assert "YOUR_GITHUB_USERNAME" not in readme
refs=set(re.findall(r'(?:src|srcset)="(assets/[^"]+\.svg)"',readme))
assert refs, "No asset references"
for ref in refs:
    assert (root/ref).is_file(),ref
    el=ET.parse(root/ref).getroot()
    assert el.tag=="{http://www.w3.org/2000/svg}svg",ref
    for node in el.iter():
        assert node.tag.split("}")[-1] not in {"script","foreignObject"},ref
        assert not any(k.lower().startswith("on") for k in node.attrib),ref
        for k,v in node.attrib.items():
            if k.endswith("href"): assert v.startswith("#"),ref
assert {p.name for p in (root/"assets/dark").glob("*.svg")}=={p.name for p in (root/"assets/light").glob("*.svg")}
print(f"PASS: 14 categories, four technical groups, {len(refs)} referenced SVG assets, dual themes.")
