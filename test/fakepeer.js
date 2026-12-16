(()=>{const bc=new BroadcastChannel('fakepeer');const peers={};
class Em{constructor(){this.h={}}on(e,f){(this.h[e]=this.h[e]||[]).push(f)}emit(e,...a){(this.h[e]||[]).forEach(f=>f(...a))}}
class Conn extends Em{constructor(me,other){super();this.me=me;this.peer=other;this.open=false}
 send(d){bc.postMessage({to:this.peer,from:this.me,k:'data',d:JSON.parse(JSON.stringify(d))})}
 close(){if(!this.open)return;this.open=false;bc.postMessage({to:this.peer,from:this.me,k:'close'});this.emit('close')}}
class Peer extends Em{constructor(id){super();this.id=id||'auto'+Math.random().toString(36).slice(2);this.conns={};peers[this.id]=this;setTimeout(()=>this.emit('open',this.id),50)}
 connect(id){const c=new Conn(this.id,id);this.conns[id]=c;bc.postMessage({to:id,from:this.id,k:'connect'});return c}
 destroy(){Object.values(this.conns).forEach(c=>c.close());delete peers[this.id]}}
bc.onmessage=({data:m})=>{const p=peers[m.to];if(!p)return;let c=p.conns[m.from];
 if(m.k==='connect'){c=new Conn(p.id,m.from);p.conns[m.from]=c;p.emit('connection',c);setTimeout(()=>{c.open=true;c.emit('open');bc.postMessage({to:m.from,from:p.id,k:'ack'})},20)}
 else if(m.k==='ack'&&c){c.open=true;c.emit('open')}
 else if(m.k==='data'&&c)c.emit('data',m.d)
 else if(m.k==='close'&&c&&c.open){c.open=false;c.emit('close')}};
window.Peer=Peer;})();
