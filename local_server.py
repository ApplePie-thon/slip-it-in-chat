
import http.server, socketserver, json, os, time, uuid, random, urllib.parse, threading
BASE=os.path.dirname(os.path.abspath(__file__))
PHRASES=['I once got lost inside a shopping mall.', 'My neighbor owns an unusually tiny bicycle.', 'I think pigeons are planning something.', 'I have strong opinions about soup.', 'My dentist says I have excellent pirate teeth.', 'I accidentally waved at a stranger for too long.', 'I keep emergency snacks in my backpack.', 'That reminds me of a very confusing Tuesday.', 'I once wore two different shoes all day.', 'My favorite spoon has a name.', 'I would trust a penguin with my secrets.', 'I think the moon looks suspicious tonight.', 'I forgot why I walked into this room.', 'My uncle collects miniature traffic cones.', 'I have never understood the appeal of olives.', 'Someone once mistook me for a tour guide.', 'I could really go for a giant pancake.', 'I believe every sandwich deserves a second chance.', 'My houseplant is doing better than I am.', 'I have a playlist for doing absolutely nothing.', 'I once took the wrong bus for forty minutes.', 'That is not how the instructions explained it.', 'I know a surprisingly good place for waffles.', 'I have a very specific way to fold towels.', 'My socks keep disappearing in pairs.', 'I once won a contest by accident.', 'I think ducks have excellent teamwork.', 'I would like to speak to the person in charge of clouds.', 'My backpack contains three completely useless items.', 'I have a secret talent for guessing cereal shapes.', 'I always forget the name of that one actor.', 'I once brought a birthday cake to the wrong house.', 'I am still recovering from a very dramatic sneeze.', 'My favorite holiday is the day after a holiday.', 'I think this conversation needs more dinosaurs.', 'I have a theory about revolving doors.', 'I once applauded when a microwave finished.', 'I would absolutely lose a staring contest with a fish.', 'I have never trusted a wobbly chair.', 'My family argues about the correct way to load a dishwasher.', 'I think my alarm clock is personally against me.', 'I once tried to teach a goldfish a trick.', 'I have a very strong memory of a purple hat.', 'Someone should make a documentary about lost buttons.', 'I think a tiny orchestra would improve this room.', 'I have been practicing my dramatic exit.', 'I once got stuck in a revolving door.', 'I would make a terrible secret agent.', 'My dream job involves naming clouds.', 'I have a completely unnecessary collection of magnets.', 'I think every town needs a public nap bench.', 'I once mistook a mannequin for a person.', 'I would like to challenge a squirrel to a race.', 'My cooking style is mostly optimistic guessing.', 'I have never seen a more confusing map.', 'I think cereal tastes better after midnight.', 'I once wore sunglasses indoors for an entire afternoon.', 'I am convinced my keys move by themselves.', 'I could probably identify a potato in a lineup.', 'I have a favorite parking spot in a grocery store.', 'I once tried to open a door that said pull.', 'I think every meeting needs a snack break.', 'My handwriting looks like a tiny weather forecast.', 'I have a surprisingly detailed opinion about umbrellas.', 'I once forgot my own phone number for a moment.', 'I would hire a raccoon to organize my desk.', 'I think elevators should play theme music.', 'I have a very dramatic relationship with alarm clocks.', 'I once spent ten minutes looking for my glasses while wearing them.', 'My ideal vacation includes absolutely no schedules.', 'I think toast is the most dependable food.', 'I have a theory that all cats know the time.', 'I once waved at someone who was waving behind me.', 'I would be terrible at hiding a birthday surprise.', 'My favorite sound is a fresh bag of chips opening.', 'I think the best ideas happen near a refrigerator.', 'I once gave directions to a place I had never visited.', 'I have a suspiciously large number of tote bags.', 'I think every office needs a tiny trophy shelf.', 'I would like to meet the inventor of pockets.', 'I once tried to pay for groceries with a library card.', 'I think a giraffe would be good at basketball.', 'I have a very important question about cheese.', 'I once accidentally joined the wrong online meeting.', 'I believe my plants judge my music choices.', 'I think a tiny hat would improve most objects.', 'I have never been able to whistle properly.', 'I once packed for a trip and forgot the suitcase.', 'I would trust a friendly robot to choose my lunch.', "I think the word 'plonk' deserves more attention.", 'I once tried to take a nap during a fireworks show.', 'I have a favorite cloud shape.', 'I think every kitchen should have a silly timer.', 'I once got confused by a self-checkout machine.', 'I would like to start a club for people who love naps.', 'I think a banana is an excellent travel companion.', 'I have a strong suspicion about that garden gnome.', 'I once wore a cape to a regular appointment.', 'I think this would be easier with a whiteboard.', 'I have a personal rule about the last cookie.', 'I once forgot what I was celebrating.', 'I would like a tiny parade in my honor.', 'I think every suitcase should have a secret compartment.', 'I have a very specific strategy for choosing a melon.', 'I once thanked a vending machine out loud.', 'I think a duck would make a good mayor.', 'I have an oddly vivid memory of a green staircase.', 'I would rather wrestle a pile of pillows than fold laundry.', 'I think every room needs one completely unnecessary button.']
TOPICS=['The best way to spend a free afternoon', 'A vacation that went unexpectedly wrong', 'Which invention should exist already?', 'The perfect snack', 'A strange thing you saw recently', 'What would make a school or workplace more fun?', 'A totally harmless conspiracy theory', 'The most underrated animal', 'A dream job nobody has thought of', 'What should be included in a time capsule?']
rooms={}
SERVER_INSTANCE=uuid.uuid4().hex[:10]
SERVER_STARTED=time.time()
lock=threading.RLock()
def clean_name(v): return str(v or "Player").strip()[:18] or "Player"
def normalize_code(v): return "".join(ch for ch in str(v or "").upper() if ch.isalnum())[:5]
def public(room):
 return {"code":room["code"],"hostId":room["hostId"],"status":room["status"],"round":room["round"],"totalRounds":5,"secondsLeft":max(0,room["secondsLeft"]-(int(time.time())-room["lastTick"]) if room["status"]=="playing" else room["secondsLeft"]),"topic":room["topic"],"players":[{k:p[k] for k in ["id","name","score","connected","phraseDone","phraseCaught"]} for p in room["players"].values()],"messages":[{k:m.get(k) for k in ["id","playerId","name","text","at","system"]} for m in room["messages"]]}
def add_sys(room,text): room["messages"].append({"id":uuid.uuid4().hex,"playerId":"","name":"Game","text":text,"at":time.time(),"system":True})
def end_round(room):
 if room["status"]!="playing": return
 for p in room["players"].values():
  if p["phraseSent"] and not p["phraseCaught"]: p["score"]+=1
 room["status"]="results";room["secondsLeft"]=0;add_sys(room,f'Round {room["round"]} ended. Uncaught phrases scored!')
 room["resultAt"]=time.time()
def start_round(room):
 if len(room["players"])<2: return False
 room["round"]+=1;room["status"]="playing";room["secondsLeft"]=180;room["lastTick"]=int(time.time())
 room["topic"]=random.choice(TOPICS);room["messages"]=[]
 for p,phrase in zip(room["players"].values(),random.sample(PHRASES,len(room["players"]))):
  p.update(phrase=phrase,phraseSent=False,phraseDone=False,phraseCaught=False,phraseMessageId=None,accused=set())
 add_sys(room,f'Round {room["round"]} started! Chat about: {room["topic"]}')
 return True
class Handler(http.server.SimpleHTTPRequestHandler):
 def __init__(self,*a,**kw): super().__init__(*a,directory=os.path.join(BASE,"public"),**kw)
 def log_message(self,*args): pass
 def jsonout(self,obj,status=200):
  b=json.dumps(obj).encode();self.send_response(status);self.send_header("Content-Type","application/json");self.send_header("Content-Length",str(len(b)));self.send_header("Access-Control-Allow-Origin","*");self.end_headers();self.wfile.write(b)
 def do_GET(self):
  if self.path.startswith("/api/diagnostics"):
   q=urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
   code=normalize_code(q.get("code",[""])[0])
   with lock:
    r=rooms.get(code)
    return self.jsonout({"serverInstance":SERVER_INSTANCE,"pid":os.getpid(),"startedAt":SERVER_STARTED,
      "requestedCode":code,"roomFound":bool(r),"roomCount":len(rooms),
      "rooms":[{"code":x["code"],"players":len(x["players"]),"status":x["status"]} for x in rooms.values()],
      "matchedRoomPlayers":[{"name":p["name"],"id":p["id"][:8]} for p in r["players"].values()] if r else []})
  if self.path.startswith("/api/state"):

   q=urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query);code=q.get("code",[""])[0].upper();token=self.headers.get("X-Player-Token","")
   with lock:
    r=rooms.get(code)
    if not r or token not in r["players"]: return self.jsonout({"error":"Room not found"},404)
    if r["status"]=="playing":
     # secondsLeft is anchored at round start; public() subtracts elapsed time.
     # Do not update it here or public() would subtract the same elapsed time twice.
     elapsed=int(time.time())-r["lastTick"]
     if max(0,180-elapsed)<=0:end_round(r)
    elif r["status"]=="results" and time.time()-r.get("resultAt",time.time())>2:
     if r["round"]>=5:
      r["status"]="finished";add_sys(r,"Game over!")
     else:
      # Automatically advance after a short results pause; no host click needed.
      start_round(r)
    self.jsonout({"state":public(r),"phrase":r["players"][token].get("phrase")})
   return
  return super().do_GET()
 def do_POST(self):
  if not self.path.startswith("/api/"): return self.jsonout({"error":"Not found"},404)
  try:data=json.loads(self.rfile.read(int(self.headers.get("Content-Length",0))) or b"{}")
  except:return self.jsonout({"error":"Invalid request"},400)
  action=self.path.split("/")[-1];token=data.get("token") or self.headers.get("X-Player-Token","")
  with lock:
   if action=="create":
    code="".join(random.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(5))
    while code in rooms:code="".join(random.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(5))
    token=uuid.uuid4().hex
    p={"id":token,"name":clean_name(data.get("name")),"score":0,"connected":True,"phrase":None,"phraseSent":False,"phraseDone":False,"phraseCaught":False,"phraseMessageId":None,"accused":set()}
    r={"code":code,"hostId":token,"status":"lobby","round":0,"secondsLeft":180,"lastTick":int(time.time()),"topic":"","players":{token:p},"messages":[]}
    rooms[code]=r;print(f"CREATE server={SERVER_INSTANCE} code={code!r}",flush=True);return self.jsonout({"token":token,"state":public(r),"serverInstance":SERVER_INSTANCE})
   if action=="join":
    code=normalize_code(data.get("code",""));r=rooms.get(code)
    if not r:
     print(f"JOIN_MISS server={SERVER_INSTANCE} received={code!r} rooms={list(rooms.keys())}",flush=True)
     return self.jsonout({"error":"Room code not found.","debug":{"serverInstance":SERVER_INSTANCE,"receivedCode":code,"knownRoomCodes":list(rooms.keys()),"roomCount":len(rooms)}},404)
    print(f"JOIN_OK server={SERVER_INSTANCE} code={code!r} playersBefore={len(r['players'])}",flush=True)
    if r["status"]!="lobby":return self.jsonout({"error":"That game has already started."},400)
    if len(r["players"])>=8:return self.jsonout({"error":"That room is full."},400)
    token=uuid.uuid4().hex;r["players"][token]={"id":token,"name":clean_name(data.get("name")),"score":0,"connected":True,"phrase":None,"phraseSent":False,"phraseDone":False,"phraseCaught":False,"phraseMessageId":None,"accused":set()}
    add_sys(r,f'{r["players"][token]["name"]} joined the room.')
    return self.jsonout({"token":token,"state":public(r),"serverInstance":SERVER_INSTANCE})
   code=normalize_code(data.get("code",""));r=rooms.get(code)
   if not r or token not in r["players"]:return self.jsonout({"error":"Room or player not found."},404)
   p=r["players"][token]
   if action=="start":
    if token!=r["hostId"]:return self.jsonout({"error":"Only the host can start."},403)
    if r["status"]!="lobby" or len(r["players"])<2:return self.jsonout({"error":"Need at least two players in the lobby."},400)
    start_round(r)
   elif action=="message":
    if r["status"]!="playing":return self.jsonout({"error":"The round is not active."},400)
    text=str(data.get("text","")).strip()[:500]
    if text:
     slipped=(not p["phraseSent"] and text.casefold()==str(p["phrase"]).casefold())
     mid=uuid.uuid4().hex;r["messages"].append({"id":mid,"playerId":token,"name":p["name"],"text":text,"at":time.time(),"system":False})
     if slipped:p.update(phraseSent=True,phraseDone=True,phraseMessageId=mid)
   elif action=="slip":
    if r["status"]!="playing" or p["phraseSent"]:return self.jsonout({"error":"Phrase already used or round inactive."},400)
    mid=uuid.uuid4().hex;r["messages"].append({"id":mid,"playerId":token,"name":p["name"],"text":p["phrase"],"at":time.time(),"system":False})
    p.update(phraseSent=True,phraseDone=True,phraseMessageId=mid)
   elif action=="accuse":
    if r["status"]!="playing":return self.jsonout({"error":"Round is not active."},400)
    mid=data.get("messageId");m=next((x for x in r["messages"] if x["id"]==mid and not x["system"]),None)
    if not m or m["playerId"]==token:return self.jsonout({"error":"You can't accuse that message."},400)
    if m.get("accused"):return self.jsonout({"error":"This message has already been accused."},400)
    m["accused"]={token};target=r["players"].get(m["playerId"])
    if target and target["phraseSent"] and target["phraseMessageId"]==mid and not target["phraseCaught"]:
     target["phraseCaught"]=True;target["phraseDone"]=True;p["score"]+=1;add_sys(r,f'{p["name"]} correctly caught {target["name"]}\'s phrase! +1 point')
     if all(x["phraseDone"] or x["phraseCaught"] for x in r["players"].values()):end_round(r)
    else:
     p["score"]-=1;add_sys(r,f'{p["name"]} made an incorrect accusation. −1 point')
   else:return self.jsonout({"error":"Unknown action."},404)
   if len(r["messages"])>250:r["messages"]=r["messages"][-250:]
   return self.jsonout({"state":public(r),"phrase":p.get("phrase")})
 def end_headers(self):
  self.send_header("Cache-Control","no-store")
  super().end_headers()
class ThreadingServer(socketserver.ThreadingMixIn,http.server.HTTPServer): daemon_threads=True
port=int(os.environ.get("PORT","3000"))
print(f"Slip It In local test server instance {SERVER_INSTANCE} running at http://127.0.0.1:{port}",flush=True)
ThreadingServer(("0.0.0.0",port),Handler).serve_forever()
