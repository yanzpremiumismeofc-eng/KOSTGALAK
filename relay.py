import asyncio, time
from fastapi import FastAPI, WebSocket
from fastapi.responses import FileResponse
from TikTokLive import TikTokLiveClient
from TikTokLive.events import CommentEvent, GiftEvent

app = FastAPI()
clients = []
mode_jam_sibuk_until = 0

TIKTOK_USERNAME = "@alvn.xd"   # GANTI INI
client = TikTokLiveClient(unique_id=TIKTOK_USERNAME)

KATA_DIIZINKAN = [
    "kantor","kerja","pulang","kampung","nenek","sakit","sekolah","kampus",
    "kuliah","belanja","pasar","rumah","keluarga","ibu","bapak","adik",
    "kakak","teman","kondangan","wisuda","liburan","dinas","interview",
    "kontrol","dokter","kondangan","reuni","nikahan"
]
KATA_DITOLAK = [
    "bulan","mars","tidur","mimpi","mantan","game","malas","nggak tau",
    "gatau","bebas","iseng","coba-coba","nyanyi","pacaran"
]

def nilai_tiket(alasan: str):
    teks = alasan.lower().strip()
    if len(teks) < 4:
        return "TOLAK", "Tiket kosong atau terlalu pendek, dek."
    for kata in KATA_DITOLAK:
        if kata in teks:
            return "TOLAK", f"Alasan '{kata}' tidak valid untuk naik kereta ini."
    for kata in KATA_DIIZINKAN:
        if kata in teks:
            return "IZINKAN", f"Alasan '{kata}' masuk akal. Silakan naik."
    return "IZINKAN", "Alasan diterima."

async def broadcast(msg):
    for ws in list(clients):
        try:
            await ws.send_json(msg)
        except Exception:
            if ws in clients:
                clients.remove(ws)

@client.on(GiftEvent)
async def on_gift(event: GiftEvent):
    global mode_jam_sibuk_until
    mode_jam_sibuk_until = time.time() + 120
    await broadcast({"type":"gift","user":event.user.nickname,"gift":event.gift.name})

@client.on(CommentEvent)
async def on_comment(event: CommentEvent):
    global mode_jam_sibuk_until
    alasan = event.comment.strip()
    if time.time() < mode_jam_sibuk_until:
        keputusan, alasan_keputusan = "IZINKAN", "Jam sibuk: semua tiket distempel."
    else:
        keputusan, alasan_keputusan = nilai_tiket(alasan)
    await broadcast({
        "type":"tiket","user":event.user.nickname,"alasan":alasan,
        "decision":keputusan,"reason":alasan_keputusan
    })

@app.websocket("/ws")
async def ws_endpoint(ws: WebSocket):
    await ws.accept()
    clients.append(ws)
    try:
        while True:
            await ws.receive_text()
    except Exception:
        if ws in clients:
            clients.remove(ws)

@app.get("/")
async def index():
    return FileResponse("overlay.html")

@app.post("/simulate")
async def simulate(body: dict):
    if body.get("type") == "gift":
        await broadcast({"type":"gift","user":body.get("user","tester"),"gift":body.get("gift","Rose")})
    else:
        await broadcast({
            "type":"tiket","user":body.get("user","tester"),
            "alasan":body.get("comment","mau ke kantor"),
            "decision":body.get("decision","IZINKAN"),
            "reason":body.get("reason","Simulasi")
        })
    return {"ok": True}

@app.on_event("startup")
async def startup():
    asyncio.create_task(client.start())
