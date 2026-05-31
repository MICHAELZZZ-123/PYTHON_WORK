import pathlib
import json
d={"a":"abc","b":[1,2,3,False,3.14,"asdf"]}
p=pathlib.Path('d.json')
s=json.dumps(d)
p.write_text(s)
s2=p.read_text()
d2=json.loads(s2)
print(d2)