import json,glob,os,sys
best=None
for f in glob.glob(os.path.expanduser('~/.claude/projects/**/*.jsonl'),recursive=True):
  for l in open(f):
    if 'PRINT AGAIN' not in l: continue
    try:m=json.loads(l).get('message',{})
    except:continue
    c=m.get('content')
    if isinstance(c,list):
      for x in c:
        if x.get('type')=='tool_use' and 'PRINT AGAIN' in x.get('input',{}).get('command',''):best=x['input']['command']
assert best
py=best.split("<<'E'\n",1)[1].split("\nE\n",1)[0]
py=py.replace("s.index(' key(0,[3.5')","s.index('key(0,[3.5')")
open('edit.py','w').write(py);print(len(py))