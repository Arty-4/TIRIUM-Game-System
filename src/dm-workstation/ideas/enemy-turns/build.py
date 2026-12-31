t=open('page.html').read()
for k,f in(('@@SCENE@@','scene.js'),('@@BRAIN@@','brain.js'),('@@SIM@@','sim.js'),('@@FAC@@','fac.json'),('@@ENV@@','env.json')): t=t.replace(k,open(f).read().replace('</script','<\\/script'))
open('index.html','w').write(t); print(len(t)//1024,'KB')
