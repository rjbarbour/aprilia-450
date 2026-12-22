import re,json,sys
ren=json.load(open('/home/claude/gen/rename.json'))
def load(f):
    d={}
    for l in open(f):
        m=re.match(r'"([^"]+)": about x ([-\d.]+)\.\.([-\d.]+), y ([-\d.]+)\.\.([-\d.]+), z ([-\d.]+)\.\.([-\d.]+) mm, ([\d.]+) mm3',l)
        if m: d[m.group(1)]=[float(x) for x in m.groups()[1:]]
    return d
a=load(sys.argv[1]); b=load(sys.argv[2]); bad=0
for k,v in a.items():
    n=ren.get(k,k)
    if n not in b: print('missing',k,n); bad+=1; continue
    dv=max(abs(x-y) for x,y in zip(v[:6],b[n][:6]))
    if dv>0.02 or abs(v[6]-b[n][6])>1: print(k,'->',n,'moved by',round(dv,2),v[:6],b[n][:6]); bad+=1
print('compared',len(a),'different',bad)
