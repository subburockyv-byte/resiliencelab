import fabric,threat,grid
for m in (fabric,threat,grid):
    for q in [{}]+[{k:'1'} for k,_ in m.run({})['toggles']]:
        assert m.run(q)==m.run(q) and m.run(q)['metrics']
print('all checks passed')
