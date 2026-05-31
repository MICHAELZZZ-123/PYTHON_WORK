from csv import Error
from pathlib import Path
path=Path('../../pi_million_digits.txt')
try:
    contents=path.read_text()
    #print(contents)
    #cd class
    #cd io
    sum=""
    lines=contents.splitlines()
    for line in lines:
        sum+=line.strip()
    print(sum)
    date="120372"
    pos=sum.index(date)
    print(pos)
except Exception as e:
    print(e)