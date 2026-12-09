"""Swap the text course links in README.md for the card-font course links.
Run from the repo root:  python3 scripts/apply_course_links.py
"""
from pathlib import Path

COURSES = [("edp611", "EDP 611", "Measurement &amp; Evaluation"), ("edp612", "EDP 612", "Intro to Research"),
           ("edp613", "EDP 613", "Statistical Methods I"), ("edp617", "EDP 617", "Program Evaluation"),
           ("edp618", "EDP 618", "Mixing Research Methods"), ("edp619", "EDP 619", "Survey Research Methods"),
           ("edp693e", "EDP 693E", "Data Visualization"), ("edp693g", "EDP 693G", "Social Network Analysis")]

p = Path("README.md")
s = p.read_text(encoding="utf-8")
a = s.index('<p align="center"><sub>')
b = s.index("</sub></p>", a) + len("</sub></p>")
links = "\n".join(
    f'  <a href="https://github.com/drabhikroy/Courses/tree/{slug}"><picture><source media="(prefers-color-scheme: dark)" '
    f'srcset="./cards/courselink-{slug}-dark.svg"><img src="./cards/courselink-{slug}-light.svg" '
    f'alt="{code} {title}" width="24%"></picture></a>' for slug, code, title in COURSES)
p.write_text(s[:a] + '<p align="center">\n' + links + "\n</p>" + s[b:], encoding="utf-8")
print("README.md updated")
