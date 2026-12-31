from playwright.sync_api import sync_playwright
p=sync_playwright().start(); b=p.chromium.launch(executable_path='/usr/bin/google-chrome'); g=b.new_page(); g.on('pageerror',lambda e:print(e.stack[:300])); g.goto('file:///home/claude/cb/index.html'); g.wait_for_timeout(900)
import re
src=''.join(open(f+'.js').read() for f in('sa','sax'))
ids=set(re.findall(r"(?<![\w.$'])([A-Za-z_$][\w$]*)(?=\s*\()",src))
print(g.evaluate("""ids=>ids.filter(i=>{try{return typeof eval(i)==='undefined'}catch(e){return true}})""",sorted(ids)))
b.close()
