
const express = require("express");
const http = require("http");
const { Server } = require("socket.io");
const crypto = require("crypto");
const app = express();
const server = http.createServer(app);
const io = new Server(server);
app.use(express.static("public"));

const PHRASES = ["I once got lost inside a shopping mall.", "My neighbor owns an unusually tiny bicycle.", "I think pigeons are planning something.", "I have strong opinions about soup.", "My dentist says I have excellent pirate teeth.", "I accidentally waved at a stranger for too long.", "I keep emergency snacks in my backpack.", "That reminds me of a very confusing Tuesday.", "I once wore two different shoes all day.", "My favorite spoon has a name.", "I would trust a penguin with my secrets.", "I think the moon looks suspicious tonight.", "I forgot why I walked into this room.", "My uncle collects miniature traffic cones.", "I have never understood the appeal of olives.", "Someone once mistook me for a tour guide.", "I could really go for a giant pancake.", "I believe every sandwich deserves a second chance.", "My houseplant is doing better than I am.", "I have a playlist for doing absolutely nothing.", "I once took the wrong bus for forty minutes.", "That is not how the instructions explained it.", "I know a surprisingly good place for waffles.", "I have a very specific way to fold towels.", "My socks keep disappearing in pairs.", "I once won a contest by accident.", "I think ducks have excellent teamwork.", "I would like to speak to the person in charge of clouds.", "My backpack contains three completely useless items.", "I have a secret talent for guessing cereal shapes.", "I always forget the name of that one actor.", "I once brought a birthday cake to the wrong house.", "I am still recovering from a very dramatic sneeze.", "My favorite holiday is the day after a holiday.", "I think this conversation needs more dinosaurs.", "I have a theory about revolving doors.", "I once applauded when a microwave finished.", "I would absolutely lose a staring contest with a fish.", "I have never trusted a wobbly chair.", "My family argues about the correct way to load a dishwasher.", "I think my alarm clock is personally against me.", "I once tried to teach a goldfish a trick.", "I have a very strong memory of a purple hat.", "Someone should make a documentary about lost buttons.", "I think a tiny orchestra would improve this room.", "I have been practicing my dramatic exit.", "I once got stuck in a revolving door.", "I would make a terrible secret agent.", "My dream job involves naming clouds.", "I have a completely unnecessary collection of magnets.", "I think every town needs a public nap bench.", "I once mistook a mannequin for a person.", "I would like to challenge a squirrel to a race.", "My cooking style is mostly optimistic guessing.", "I have never seen a more confusing map.", "I think cereal tastes better after midnight.", "I once wore sunglasses indoors for an entire afternoon.", "I am convinced my keys move by themselves.", "I could probably identify a potato in a lineup.", "I have a favorite parking spot in a grocery store.", "I once tried to open a door that said pull.", "I think every meeting needs a snack break.", "My handwriting looks like a tiny weather forecast.", "I have a surprisingly detailed opinion about umbrellas.", "I once forgot my own phone number for a moment.", "I would hire a raccoon to organize my desk.", "I think elevators should play theme music.", "I have a very dramatic relationship with alarm clocks.", "I once spent ten minutes looking for my glasses while wearing them.", "My ideal vacation includes absolutely no schedules.", "I think toast is the most dependable food.", "I have a theory that all cats know the time.", "I once waved at someone who was waving behind me.", "I would be terrible at hiding a birthday surprise.", "My favorite sound is a fresh bag of chips opening.", "I think the best ideas happen near a refrigerator.", "I once gave directions to a place I had never visited.", "I have a suspiciously large number of tote bags.", "I think every office needs a tiny trophy shelf.", "I would like to meet the inventor of pockets.", "I once tried to pay for groceries with a library card.", "I think a giraffe would be good at basketball.", "I have a very important question about cheese.", "I once accidentally joined the wrong online meeting.", "I believe my plants judge my music choices.", "I think a tiny hat would improve most objects.", "I have never been able to whistle properly.", "I once packed for a trip and forgot the suitcase.", "I would trust a friendly robot to choose my lunch.", "I think the word 'plonk' deserves more attention.", "I once tried to take a nap during a fireworks show.", "I have a favorite cloud shape.", "I think every kitchen should have a silly timer.", "I once got confused by a self-checkout machine.", "I would like to start a club for people who love naps.", "I think a banana is an excellent travel companion.", "I have a strong suspicion about that garden gnome.", "I once wore a cape to a regular appointment.", "I think this would be easier with a whiteboard.", "I have a personal rule about the last cookie.", "I once forgot what I was celebrating.", "I would like a tiny parade in my honor.", "I think every suitcase should have a secret compartment.", "I have a very specific strategy for choosing a melon.", "I once thanked a vending machine out loud.", "I think a duck would make a good mayor.", "I have an oddly vivid memory of a green staircase.", "I would rather wrestle a pile of pillows than fold laundry.", "I think every room needs one completely unnecessary button."];
const TOPICS = [
  "The best way to spend a free afternoon",
  "A vacation that went unexpectedly wrong",
  "Which invention should exist already?",
  "The perfect snack",
  "A strange thing you saw recently",
  "What would make a school or workplace more fun?",
  "A totally harmless conspiracy theory",
  "The most underrated animal",
  "A dream job nobody has thought of",
  "What should be included in a time capsule?"
];
const rooms = new Map();
const makeCode = () => {
  const chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789";
  return Array.from({length:5},()=>chars[Math.floor(Math.random()*chars.length)]).join("");
};
const safeName = s => String(s||"Player").trim().slice(0,18) || "Player";
function publicRoom(room) {
  return {
    code:room.code, hostId:room.hostId, status:room.status,
    round:room.round, totalRounds:5, secondsLeft:room.secondsLeft,
    topic:room.topic,
    players:[...room.players.values()].map(p=>({
      id:p.id,name:p.name,score:p.score,connected:p.connected,
      phraseDone:p.phraseDone,phraseCaught:p.phraseCaught
    })),
    messages:room.messages.map(m=>({
      id:m.id,playerId:m.playerId,name:m.name,text:m.text,at:m.at,
      claimed:false,system:m.system
    }))
  };
}
function emitRoom(room) { io.to(room.code).emit("state", publicRoom(room)); }
function systemMessage(room,text) {
  room.messages.push({id:crypto.randomUUID(),playerId:"",name:"Game",text,at:Date.now(),claimed:false,system:true});
  if(room.messages.length>250) room.messages.shift();
}
function stopTimer(room) { if(room.timer) clearInterval(room.timer); room.timer=null; }
function endRound(room) {
  if(room.status!=="playing") return;
  stopTimer(room);
  for(const p of room.players.values()) {
    if(p.phraseSent && !p.phraseCaught) p.score+=1;
  }
  room.status="results";
  room.secondsLeft=0;
  systemMessage(room,`Round ${room.round} ended. Uncaught phrases scored!`);
  emitRoom(room);
  setTimeout(()=>{
    if(!rooms.has(room.code) || room.status!=="results") return;
    if(room.round>=5) {
      room.status="finished";
      const sorted=[...room.players.values()].sort((a,b)=>b.score-a.score);
      systemMessage(room,`Game over! ${sorted[0]?.name||"A player"} wins with ${sorted[0]?.score||0} points.`);
      emitRoom(room);
    } else {
      room.status="lobby";
      room.messages=[];
      emitRoom(room);
    }
  },5000);
}
function socketEmitPhrase(p){ const s=io.sockets.sockets.get(p.id); if(s) s.emit("privatePhrase",p.phrase); }
function startRound(room) {
  if(room.players.size<2) return false;
  stopTimer(room);
  room.round++;
  room.status="playing";
  room.secondsLeft=180;
  room.topic=TOPICS[Math.floor(Math.random()*TOPICS.length)];
  room.messages=[];
  const shuffled=[...PHRASES].sort(()=>Math.random()-0.5);
  let i=0;
  for(const p of room.players.values()) {
    p.phrase=shuffled[i++ % shuffled.length];
    p.phraseSent=false;p.phraseDone=false;p.phraseCaught=false;socketEmitPhrase(p);
    p.phraseMessageId=null;p.claimed=false;p.accusedBy=new Set();
  }
  systemMessage(room,`Round ${room.round} started! Chat about: ${room.topic}`);
  emitRoom(room);
  room.timer=setInterval(()=>{
    if(room.status!=="playing") return;
    room.secondsLeft--;
    if(room.secondsLeft<=0) endRound(room);
    else io.to(room.code).emit("tick",{secondsLeft:room.secondsLeft});
  },1000);
  return true;
}
io.on("connection",socket=>{
  socket.on("createRoom",({name}={})=>{
    let code=makeCode(); while(rooms.has(code)) code=makeCode();
    const room={code,hostId:socket.id,status:"lobby",round:0,secondsLeft:180,topic:"",
      players:new Map(),messages:[],timer:null};
    room.players.set(socket.id,{id:socket.id,name:safeName(name),score:0,connected:true,
      phrase:null,phraseSent:false,phraseDone:false,phraseCaught:false,phraseMessageId:null,
      claimed:false,accusedBy:new Set()});
    rooms.set(code,room);socket.join(code);socket.emit("joined",publicRoom(room));socket.emit("privatePhrase",room.players.get(socket.id).phrase);emitRoom(room);
  });
  socket.on("joinRoom",({code,name}={})=>{
    code=String(code||"").toUpperCase().trim();
    const room=rooms.get(code);
    if(!room){socket.emit("errorMessage","Room code not found.");return;}
    if(room.status!=="lobby"){socket.emit("errorMessage","That game has already started.");return;}
    if(room.players.size>=8){socket.emit("errorMessage","This room is full (8 players).");return;}
    const p={id:socket.id,name:safeName(name),score:0,connected:true,phrase:null,phraseSent:false,
      phraseDone:false,phraseCaught:false,phraseMessageId:null,claimed:false,accusedBy:new Set()};
    room.players.set(socket.id,p);socket.join(code);socket.emit("joined",publicRoom(room));
    systemMessage(room,`${p.name} joined the room.`);emitRoom(room);
  });
  socket.on("startGame",()=>{
    const room=[...rooms.values()].find(r=>r.players.has(socket.id));
    if(!room||room.hostId!==socket.id){socket.emit("errorMessage","Only the host can start.");return;}
    if(room.status!=="lobby"||room.players.size<2){socket.emit("errorMessage","Need at least 2 players in the lobby.");return;}
    startRound(room);
  });
  socket.on("sendMessage",({text}={})=>{
    const room=[...rooms.values()].find(r=>r.players.has(socket.id));
    const p=room?.players.get(socket.id);
    if(!room||room.status!=="playing"||!p)return;
    text=String(text||"").trim().slice(0,500);if(!text)return;
    const slipped = !p.phraseSent && text.toLocaleLowerCase()===String(p.phrase||"").toLocaleLowerCase();
    const m={id:crypto.randomUUID(),playerId:p.id,name:p.name,text,at:Date.now(),claimed:slipped,system:false,accusedBy:new Set()};
    room.messages.push(m);if(room.messages.length>250)room.messages.shift();
    if(slipped){p.phraseSent=true;p.phraseDone=true;p.phraseMessageId=m.id;p.claimed=true;}
    emitRoom(room);
  });
  socket.on("slipPhrase",()=>{
    const room=[...rooms.values()].find(r=>r.players.has(socket.id));
    const p=room?.players.get(socket.id);
    if(!room||room.status!=="playing"||!p||p.phraseSent||p.phraseCaught)return;
    const m={id:crypto.randomUUID(),playerId:p.id,name:p.name,text:p.phrase,at:Date.now(),claimed:true,system:false,accusedBy:new Set()};
    room.messages.push(m);if(room.messages.length>250)room.messages.shift();
    p.phraseSent=true;p.phraseDone=true;p.phraseMessageId=m.id;p.claimed=true;
    emitRoom(room);
  });
  socket.on("accuse",({messageId}={})=>{
    const room=[...rooms.values()].find(r=>r.players.has(socket.id));
    const accuser=room?.players.get(socket.id);
    if(!room||room.status!=="playing"||!accuser)return;
    const m=room.messages.find(x=>x.id===messageId&&!x.system);
    if(!m||m.playerId===socket.id)return;
    if(!m.accusedBy)m.accusedBy=new Set();
    if(m.accusedBy.has(socket.id))return;
    m.accusedBy.add(socket.id);
    const target=room.players.get(m.playerId);
    if(target && !target.phraseCaught && target.phraseSent && target.phraseMessageId===m.id){
      target.phraseCaught=true;target.phraseDone=true;
      accuser.score+=1;
      systemMessage(room,`${accuser.name} correctly caught ${target.name}'s phrase! +1 point`);
      emitRoom(room);
      if([...room.players.values()].every(p=>p.phraseDone||p.phraseCaught)) endRound(room);
    } else {
      accuser.score-=1;
      systemMessage(room,`${accuser.name} made an incorrect accusation. −1 point`);
      emitRoom(room);
    }
  });
  socket.on("nextRound",()=>{
    const room=[...rooms.values()].find(r=>r.players.has(socket.id));
    if(!room||room.hostId!==socket.id||room.status!=="lobby")return;
    startRound(room);
  });
  socket.on("disconnect",()=>{
    const room=[...rooms.values()].find(r=>r.players.has(socket.id));
    if(!room)return;
    const p=room.players.get(socket.id);if(p)p.connected=false;
    if(room.hostId===socket.id) {
      const next=[...room.players.values()].find(x=>x.connected);
      if(next)room.hostId=next.id;
    }
    emitRoom(room);
    if([...room.players.values()].every(x=>!x.connected)){stopTimer(room);rooms.delete(room.code);}
  });
});
const PORT=process.env.PORT||3000;
server.listen(PORT,()=>console.log(`Slip It In running on port ${PORT}`));
