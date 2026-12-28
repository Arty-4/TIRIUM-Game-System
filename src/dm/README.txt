The DM Dashboard's base page, split into parts (it carries the whole soundboard and is too big for one file).
This is not what ships: tools/build_dm.py joins it and adds the shell in src/dm-workstation. See CLAUDE.md in the repo root.
To rebuild only the base page:
  Mac/Linux:  cat "Tirium DM Dashboard.html.part"* > "Tirium DM Dashboard.html"
  Windows:    copy /b "Tirium DM Dashboard.html.part1"+"Tirium DM Dashboard.html.part2"+"Tirium DM Dashboard.html.part3" "Tirium DM Dashboard.html"
