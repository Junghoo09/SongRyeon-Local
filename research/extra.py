"""Post-hoc stress test: new wording, same documents, 128 unique targets."""
from data import names,docs,topics
import json, http.client, struct
from pathlib import Path
phrases=["매달 송금할 금액은?", "사람들이 모이는 곳은?", "잔치는 언제 열려?", "신입을 받는 기한은?", "그날 가져갈 물건은?", "두고 온 우산을 찾으려면?", "다들 몇 시에 와?", "주문 개수가 궁금해."]
queries=[f"{n}에서 {q}" for n in names for q in phrases]
if __name__=="__main__":
    raw=bytearray()
    for i in range(0,len(queries),16):
        c=http.client.HTTPConnection("127.0.0.1",11434,timeout=160)
        c.request("POST","/api/embed",json.dumps(dict(model="embeddinggemma:latest",input=queries[i:i+16])),{"Content-Type":"application/json"})
        r=c.getresponse()
        assert r.status==200
        for v in json.load(r)["embeddings"]: raw.extend(struct.pack("<768f",*v))
        c.close()
    assert len(raw)==128*768*4
    Path("extra.f32").write_bytes(raw)
