from pathlib import Path
import csv,statistics as stat,math
root=Path(__file__).resolve().parent
modes=['Solid fill','Opaque boxes','Opaque labels','Translucent rows','Rounded translucent','Single row','Changing label','No damage']
def records(p,key):
    return [[int(x) for x in line.split()[1:]] for line in p.read_text().splitlines() if line.startswith(key+' ')]
def p95(samples):return sorted(samples)[math.ceil(0.95*len(samples))-1]
expected=[list(map(int,x.split()))[1:] for x in (root/'host.txt').read_text().splitlines()]
data={}
with (root/'mixer.csv').open('w',newline='') as out:
    w=csv.writer(out)
    w.writerow(['version','workload','intervals','min_us','mean_us','max_us','peak_mixer_work_us'])
    for version in ['stable','master','glyph','tight']:
        d=root/version
        data[version]=[[] for _ in modes]
        for group,files in [('control',['start0','start6']),('render',['tiles'+str(i) for i in range(1,6)])]:
            mixer=[]
            for sweep,file in enumerate(files):
                p=d/(file+'.txt')
                a,=records(p,'M')
                assert len(a)==10 and a[0]>1
                mixer.append(a)
                if group=='control': continue
                rows=records(p,'T')
                assert len(rows)==128 and len(expected)==640
                for i,r in enumerate(rows):
                    assert len(r)==7 and r[4:]==expected[sweep*128+i],(version,file,i,r[4:],expected[sweep*128+i])
                    if i%16>=4:data[version][i//16].append(r[3])
            n=sum(a[0]-1 for a in mixer)
            line=[version,group,n,min(a[2] for a in mixer),round(sum(a[1] for a in mixer)/n,5),max(a[3] for a in mixer),max(a[-1] for a in mixer)]
            w.writerow(line);print(*line)
with (root/'timing.csv').open('w',newline='') as out:
    w=csv.writer(out)
    w.writerow(['mode','version','n','median_us','p95_us','savings_vs_master_pct','savings_vs_stable_pct','sweep_medians_us'])
    for i,mode in enumerate(modes):
        x,y=[stat.median(data[v][i]) for v in ['stable','master']]
        for v in data:
            c=data[v][i]
            assert len(c)==60
            m=stat.median(c)
            line=[mode,v,len(c),m,p95(c),round(100*(y-m)/y,2),round(100*(x-m)/x,2),' '.join(str(stat.median(c[j:j+12])) for j in range(0,60,12))]
            w.writerow(line)
            if v in ['glyph','tight']: print(*line)
