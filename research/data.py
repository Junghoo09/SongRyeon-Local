import random, json, http.client, hashlib, struct
from pathlib import Path
names="별빛 바다 노을 달빛 새벽 은하 솔잎 구름 바람 소나기 안개 빗방울 물결 숲길 산들 햇살".split()
topics=[
("모임 회비","한 달에 얼마 내야 해?","만원"),
("회의 장소","다 같이 어디에서 만나지?","층"),
("정기 행사 날짜","축제가 며칠이더라?","일"),
("신규 회원 모집 기간","새로 가입하려면 몇 주간 신청할 수 있어?","주"),
("행사 준비물","축제에 뭘 챙겨 가야 하지?","번 도구"),
("분실물 보관함","잃어버린 물건은 어느 칸에서 찾지?","번 칸"),
("모임 시작 시각","몇 시부터 모이더라?","시"),
("공동 구매 수량","같이 주문한 건 몇 개야?","개")]
docs=[f"{n} 동아리의 {a} 기록은 {1+(i*3+j*7)%12}{u}." for i,n in enumerate(names) for j,(a,b,u) in enumerate(topics)]
queries=[]
for seed in range(7,12):
    rng=random.Random(seed)
    for i,n in enumerate(names):
        j=(rng.randrange(8)+seed)%8
        queries.append((seed,f"{n} 동아리 {topics[j][1]}",8*i+j))
if __name__=="__main__":
    def call(route,p=None):
        c=http.client.HTTPConnection("127.0.0.1",11434,timeout=160)
        c.request("POST" if p else "GET","/api/"+route,json.dumps(p) if p else None,{"Content-Type":"application/json"})
        r=c.getresponse()
        assert r.status==200,r.status
        return json.load(r)
    model="embeddinggemma:latest"
    digest=next(m['digest'] for m in call("tags")["models"] if m["name"]==model)
    lines=docs+[q for _,q,_ in queries]
    raw=bytearray()
    for i in range(0,len(lines),16):
        for v in call("embed",dict(model=model,input=lines[i:i+16]))["embeddings"]:
            raw.extend(struct.pack("<768f",*v))
    assert len(raw)==len(lines)*768*4
    Path("synthetic.f32").write_bytes(raw)
    print(digest,hashlib.sha256(raw).hexdigest())

