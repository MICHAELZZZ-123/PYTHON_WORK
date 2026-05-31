import pathlib
import json
def greet():
    name0=json.loads(p.read_text())
    print(f"Hello, {name0}!")
p=pathlib.Path("b.json")
if p.exists():
    greet()
else:
    name=input("Please enter your name.\n")
    n=json.dumps(name)
    p.write_text(n)
    greet()