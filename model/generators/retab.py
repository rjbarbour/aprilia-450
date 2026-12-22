# Renames the flat body names in a tab file to the sub-assembly names that asm.py wrote to rename.json
import re, json, sys
ren = json.load(open('/home/claude/gen/rename.json'))
def rename_text(s):
    pat = re.compile(r'(?<![\w.])(' + '|'.join(sorted(map(re.escape, ren), key=len, reverse=True)) + r')(?![\w])')
    return pat.sub(lambda m: ren[m.group(1)], s)
if __name__ == '__main__':
    p = sys.argv[1]; s = open(p).read()
    s = rename_text(s)
    s = s.replace('"motor": "spin"', '"motor": "crank_train.spin"').replace('"joints": {"spin"', '"joints": {"crank_train.spin"')
    open(p, 'w').write(s)
