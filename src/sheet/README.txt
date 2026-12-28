The sheet's html is split into parts (GitHub's 25 MB upload limit). tools/build_sheet.py joins them and builds the apps.
To rebuild only the page:
  Mac/Linux:  cat "TIRIUM Character Sheet.html.part"* > "TIRIUM Character Sheet.html"
  Windows:    copy /b "TIRIUM Character Sheet.html.part1"+"TIRIUM Character Sheet.html.part2"+"TIRIUM Character Sheet.html.part3" "TIRIUM Character Sheet.html"
