"""Run inside research/ with Python 3.12 and NumPy 2.x."""
from data import queries,docs
import numpy as np, json, math, sys, hashlib
from collections import Counter
from pathlib import Path
sys.path.insert(0,str(Path('..').resolve()))
import song
raw=Path("synthetic.f32").read_bytes()
assert hashlib.sha256(raw).hexdigest()=="1a03795d0fdaf2c4b236f6ab616b04677a17248a0b492f7cb3b8a0b46f8aed77"
V=np.frombuffer(raw,dtype="<f4").reshape(-1,768)
n=len(docs)
extra="--extra" in sys.argv
if extra:
    import extra as second
    raw2=Path("extra.f32").read_bytes()
    assert hashlib.sha256(raw2).hexdigest()=="c1199c2b8e9360454beb609b1fe972f7bea6d6fee354f0d9f09075b765e95365"
    V=np.vstack([V[:n],np.frombuffer(raw2,dtype="<f4").reshape(-1,768)])
    queries=[(None,q,i) for i,q in enumerate(second.queries)]
rows=[("synthetic",i,d,v.tobytes()) for i,(d,v) in enumerate(zip(docs,V))]
def matrix(bits):
    if bits==32:
        v=V.astype(float)
        return v@v[:n].T
    scale=np.max(abs(V),axis=1,keepdims=True)/(2**(bits-1)-1)
    a=np.rint(V/scale).astype(np.int32)
    if bits==4:
        packed=((a[:,::2]&15) | ((a[:,1::2]&15)<<4)).astype(np.uint8)
        restored=np.stack((packed&15,packed>>4),axis=-1).astype(np.int32).reshape(a.shape)
        restored[restored>=8]-=16
        assert np.array_equal(restored,a)
        a=restored
        print("Packed index with scales:",packed[:n].nbytes+scale[:n].nbytes)
    return (a@a[:n].T)*scale.astype(float)*scale[:n].T
M={b:matrix(b) for b in (32,8,4)}
def rank(i,lex,bits,steps):
    sim=M[bits][n+i]
    base=sim+.85*lex
    pool=np.argsort(-base,kind='stable')[:64]
    f=base[pool]
    if steps:
        g=M[bits][np.ix_(pool,pool)]
        rate=1/(1+abs(g).sum(1).max())
        z=np.zeros(len(pool))
        for _ in range(steps):
            z=np.maximum(0,z+rate*(f-g@z-.12-.10*z))
        f=.5*(f+z/max(.45,z.max()))
    return [int(j) for j in pool[np.argsort(-f,kind="stable")] if lex[j]>.07 or sim[j]>.43][:6]
records=[]
for i,(seed,q,target) in enumerate(queries):
    common=[song.grams(q)&song.grams(d) for d in docs]
    count=Counter(g for a in common for g in a)
    lex=np.array([sum(math.log((n+1)/(count[g]+1))+.18 for g in a) for a in common])
    lex/=max(10,max(lex))
    ref=[r[1] for r in song.rank(rows,q,V[n+i].tolist())]
    results={f"{b}b_{k}":rank(i,lex,b,k) for b in M for k in (0,16)}
    assert results["32b_16"]==ref,(i,ref,results)
    records.append(dict(seed=seed,q=q,target=target,answers=results))
out={}
for name in results:
    def report(group):
        a=[(r['target'],r['answers'][name],r['answers']['32b_16']) for r in group]
        return dict(n=len(a),hit1=sum(y in p[:1] for y,p,_ in a),hit6=sum(y in p for y,p,_ in a),
                    agree=sum(p[:1]==ref[:1] for y,p,ref in a))
    out[name]=dict(total=report(records),seeds=[] if extra else [report(records[j:j+16]) for j in range(0,80,16)])
    print(name,out[name]['total'])
Path("extra.json" if extra else "scores.json").write_text(json.dumps(dict(summary=out,records=records),ensure_ascii=False,indent=1),encoding="utf8")

