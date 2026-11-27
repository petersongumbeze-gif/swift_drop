# special_delivery_app_v3.py
# Run: python special_delivery_app_v3.py -> open http://localhost:8000
# Wallpaper slideshow + Driver + EcoCash

import json, random
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

DRIVERS = [
    {"id": 1, "name": "Tawanda M.", "vehicle": "Bike", "rating": 4.9, "trips": 1240, "plate": "AFK 1234", "eta": "5 min", "img": "TM"},
    {"id": 2, "name": "Chipo N.", "vehicle": "Car", "rating": 4.8, "trips": 890, "plate": "AGX 5678", "eta": "8 min", "img": "CN"},
    {"id": 3, "name": "Farai K.", "vehicle": "Van", "rating": 4.9, "trips": 2100, "plate": "AEZ 9012", "eta": "12 min", "img": "FK"},
    {"id": 4, "name": "Rutendo S.", "vehicle": "Truck", "rating": 4.7, "trips": 640, "plate": "ADD 3456", "eta": "15 min", "img": "RS"},
]
VEHICLES = {
    "Bike": {"base": 2.0, "per_km": 0.80},
    "Car": {"base": 3.5, "per_km": 1.20},
    "Van": {"base": 6.0, "per_km": 1.80},
    "Truck": {"base": 12.0, "per_km": 2.80},
}
SPECIAL_TYPES = {"Normal": 1.0, "Fragile": 1.25, "Food / Cold": 1.15, "Urgent - Express": 1.60, "Confidential Documents": 1.30}
ORDERS = []

def calc_price(vehicle, dist, special):
    v = VEHICLES[vehicle]
    return round((v["base"] + v["per_km"] * dist) * SPECIAL_TYPES[special], 2)

HTML = r"""
<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>SwiftDrop - Special Deliveries</title>
<style>
*{box-sizing:border-box;font-family:Arial,sans-serif} body{margin:0;background:#111}

/* ===== SLIDESHOW WALLPAPER ===== */
.slideshow{position:fixed;inset:0;z-index:0;overflow:hidden;background:#111}
.slide{position:absolute;inset:0;background-size:cover;background-position:center;opacity:0;transition:opacity 1.2s ease-in-out}
.slide.active{opacity:1}
.slide::after{content:'';position:absolute;inset:0;background:linear-gradient(to bottom, rgba(0,0,0,.55), rgba(0,0,0,.65) 60%, rgba(0,0,0,.85))}
.slide-caption{position:absolute;left:0;right:0;bottom:0;z-index:2;color:#fff;padding:18px;text-align:center}
.slide-caption h2{margin:0;font-size:24px} .slide-caption p{margin:4px 0 0;font-size:13px;opacity:.9}
.dots{position:absolute;bottom:88px;left:0;right:0;z-index:3;display:flex;justify-content:center;gap:8px}
.dot{width:10px;height:10px;border-radius:50%;background:rgba(255,255,255,.5);cursor:pointer;border:2px solid #fff}
.dot.active{background:#a8ff00;border-color:#a8ff00}
.slide-arrow{position:absolute;top:45%;z-index:3;background:rgba(0,0,0,.5);color:#fff;border:none;width:38px;height:38px;border-radius:50%;font-size:18px;cursor:pointer}
.slide-arrow.left{left:10px} .slide-arrow.right{right:10px}
.slide-tag{position:absolute;top:14px;left:14px;z-index:3;background:#a8ff00;color:#111;padding:6px 12px;border-radius:20px;font-size:12px;font-weight:bold}

/* ===== APP ON TOP OF WALLPAPER ===== */
.top{background:rgba(0,0,0,.85);backdrop-filter:blur(8px);color:#fff;padding:14px 16px;display:flex;justify-content:space-between;position:sticky;top:0;z-index:10}
.top b{font-size:20px} .top b span{color:#a8ff00} .pill{background:#a8ff00;color:#111;padding:6px 12px;border-radius:20px;font-weight:bold;font-size:13px}
.container{max-width:480px;margin:0 auto;padding:12px;padding-bottom:120px;position:relative;z-index:5}
.hero{background:rgba(255,255,255,.95);border-radius:16px;padding:14px;text-align:center;margin-top:12px}
.hero h1{margin:0;font-size:22px} .hero p{margin:6px 0 0;color:#555;font-size:13px}
.card{background:rgba(255,255,255,.97);border-radius:16px;padding:14px;margin-top:12px;box-shadow:0 4px 16px rgba(0,0,0,.3)}
label{font-size:12px;color:#666;font-weight:bold} input,select{width:100%;padding:12px;margin:6px 0 12px;border:1px solid #ddd;border-radius:12px;font-size:15px}
.row{display:flex;gap:10px} .row>div{flex:1}
.vehicle-grid{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.vehicle{border:2px solid #eee;border-radius:14px;padding:12px;text-align:center;cursor:pointer} .vehicle.active{border-color:#111;background:#f7ffe0}
.chips{display:flex;gap:8px;flex-wrap:wrap} .chip{padding:8px 12px;border-radius:20px;border:1px solid #ddd;cursor:pointer;font-size:13px} .chip.active{background:#111;color:#fff}
.price-box{display:flex;justify-content:space-between;align-items:center;background:#111;color:#fff;border-radius:14px;padding:14px;margin-top:12px}
.price-box h2{margin:0;font-size:28px;color:#a8ff00}
.btn{width:100%;padding:15px;border:none;border-radius:14px;font-size:16px;font-weight:bold;cursor:pointer;margin-top:10px}
.btn-green{background:#a8ff00;color:#111} .btn-black{background:#111;color:#fff} .btn-blue{background:#0057ff;color:#fff} .btn-outline{background:#fff;border:2px solid #111;color:#111}
.driver{display:flex;gap:12px;align-items:center;border:1px solid #eee;border-radius:14px;padding:12px;margin-top:10px} .driver.active{border-color:#111;background:#f7ffe0}
.avatar{width:48px;height:48px;border-radius:50%;background:#111;color:#a8ff00;display:flex;align-items:center;justify-content:center;font-weight:bold;flex-shrink:0}
.tabs{display:flex;gap:8px;margin-top:12px} .tab{flex:1;text-align:center;padding:10px;background:rgba(255,255,255,.95);border-radius:12px;font-size:13px;font-weight:bold;cursor:pointer} .tab.active{background:#111;color:#fff}
.hidden{display:none} .success{background:#e6ffcc;border:1px solid #a8ff00;padding:12px;border-radius:12px;margin-top:12px}
.badge{padding:4px 8px;border-radius:20px;font-size:11px;font-weight:bold} .b-pending{background:#ffeeba}
.ecocash{background:linear-gradient(135deg,#0057ff,#00aaff);color:#fff;border-radius:16px;padding:16px;margin-top:12px}
.gallery{display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px;margin-top:10px} .gallery img{width:100%;height:70px;object-fit:cover;border-radius:10px;cursor:pointer;border:2px solid transparent} .gallery img.active{border-color:#a8ff00}
</style></head><body>

<!-- SLIDESHOW -->
<div class="slideshow" id="slideshow">
  <div class="slide active" style="background-image:url('https://images.unsplash.com/photo-1586880244406-556ebe35f282?w=900&q=80')"></div>
  <div class="slide" style="background-image:url('https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=900&q=80')"></div>
  <div class="slide" style="background-image:url('https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=900&q=80')"></div>
  <div class="slide" style="background-image:url('https://images.unsplash.com/photo-1586953208448-b95a79798f07?w=900&q=80')"></div>
  <div class="slide" style="background-image:url('https://images.unsplash.com/photo-1587293852726-70cdb56c2866?w=900&q=80')"></div>
  <div class="slide" style="background-image:url('https://images.unsplash.com/photo-1607082348824-0a96f2a4b9da?w=900&q=80')"></div>
  <div class="slide-tag" id="slideTag">📦 PARCELS</div>
  <button class="slide-arrow left" onclick="prevSlide()">‹</button>
  <button class="slide-arrow right" onclick="nextSlide()">›</button>
  <div class="slide-caption"><h2 id="slideTitle">Parcels Delivered Fast</h2><p id="slideSub">Boxes, packages & online orders - Harare to anywhere</p></div>
  <div class="dots" id="dots"></div>
</div>

<div class="top"><b>Swift<span>Drop</span></b><div class="pill">HARARE • USD</div></div>
<div class="container">

<div class="hero"><h1>🚀 Special Deliveries</h1><p>Parcels • Food • Furniture • Documents • Fragile</p>
<!-- Mini gallery to jump to a slide -->
<div class="gallery" id="gallery"></div>
<small style="color:#888">Tap a photo above to change wallpaper • Auto-slides every 5s</small>
</div>

<div class="tabs">
<div class="tab active" onclick="showTab('book',this)">📦 Customer</div>
<div class="tab" onclick="showTab('driver',this)">🛵 Driver</div>
<div class="tab" onclick="showTab('orders',this)">🧾 Orders</div>
</div>

<div id="tab-book">
<div class="card">
<label>PICKUP</label><input id="pickup" value="Avondale, Harare">
<label>DROP-OFF</label><input id="dropoff" value="Borrowdale, Harare">
<div class="row"><div><label>DISTANCE (KM)</label><input id="distance" type="number" value="8"></div><div><label>WEIGHT (KG)</label><input id="weight" type="number" value="5"></div></div>
<label>WHAT ARE YOU SENDING?</label><input id="item" value="Laptop in box">
<label>YOUR PRICE OFFER (USD)</label><input id="offer" type="number" value="10">
<label>SPECIAL TYPE</label><div class="chips" id="specialChips"></div>
</div>
<div class="card"><label>CHOOSE VEHICLE</label><div class="vehicle-grid" id="vehicleGrid"></div>
<div class="price-box"><div><small>ESTIMATED FAIR PRICE</small><h2 id="price">$0.00</h2><small id="priceDetail"></small></div><div style="text-align:right"><small>Your offer</small><div id="offerDisplay" style="font-size:18px;font-weight:bold">$10</div><small id="offerMsg"></small></div></div>
<button class="btn btn-green" onclick="findDrivers()">🔍 FIND DRIVERS</button></div>
<div class="card hidden" id="driverCard"><label>CHOOSE YOUR DRIVER</label><div id="driverList"></div>
<button class="btn btn-black" onclick="confirmOrder()">✅ CONFIRM DELIVERY</button><div id="orderResult"></div></div>
<div class="card hidden" id="paymentCard"><h3 style="margin:0">💳 Pay For Your Delivery</h3><p style="font-size:13px;color:#666">Order: <b id="payOrderId"></b> • Amount: <b id="payAmount"></b></p>
<div class="ecocash"><h3>💙 EcoCash Payment</h3>
<label style="color:#fff">ECOCASH NUMBER</label><input id="ecocashNumber" placeholder="077xxxxxxx" value="0771234567">
<label style="color:#fff">PIN (Demo: 1234)</label><input id="ecocashPin" type="password" value="1234">
<button class="btn btn-green" onclick="payEcoCash()">💙 PAY WITH ECOCASH</button>
<small>Or dial <b>*151#</b> > Send Money</small></div>
<button class="btn btn-outline" onclick="payCash()">💵 Pay Cash on Delivery</button>
<div id="payResult"></div></div>
</div>

<div id="tab-driver" class="hidden">
<div class="card"><h3 style="margin:0">🛵 Driver Dashboard</h3><p style="font-size:13px;color:#666">Logged in as: <b id="driverName">Tawanda M. - Bike</b></p>
<label>SWITCH DRIVER</label><select id="driverSelect" onchange="switchDriver()"><option value="1">Tawanda M. - Bike</option><option value="2">Chipo N. - Car</option><option value="3">Farai K. - Van</option><option value="4">Rutendo S. - Truck</option></select>
<div class="row"><div style="background:#f7ffe0;padding:12px;border-radius:12px;text-align:center"><b id="driverEarnings" style="font-size:20px">$0</b><br><small>Today Earnings</small></div><div style="background:#eee;padding:12px;border-radius:12px;text-align:center"><b id="driverTrips">0</b><br><small>Trips Today</small></div></div>
<button class="btn btn-green" onclick="loadPending()">🔄 Refresh New Requests</button></div>
<div class="card"><h3 style="margin:0">📥 New Requests</h3><div id="pendingList"><p>No new requests.</p></div></div>
<div class="card"><h3 style="margin:0">🚚 My Active Delivery</h3><div id="activeList"><p>No active delivery.</p></div></div>
</div>

<div id="tab-orders" class="hidden"><div class="card"><h3 style="margin:0">My Orders + Tracking</h3><div id="ordersList"></div><button class="btn btn-black" onclick="loadOrders()">Refresh</button></div></div>
</div>

<script>
// ===== SLIDESHOW DATA =====
const SLIDES=[
  {tag:'📦 PARCELS', title:'Parcels Delivered Fast', sub:'Boxes, packages & online orders - Harare to anywhere', img:'https://images.unsplash.com/photo-1586880244406-556ebe35f282?w=400&q=80'},
  {tag:'🍔 FOOD', title:'Hot Food, Still Hot', sub:'Cakes, lunch, groceries - cold chain & careful handling', img:'https://images.unsplash.com/photo-1565299624946-b28f40a0ae38?w=400&q=80'},
  {tag:'🛋️ FURNITURE', title:'Furniture & House Moving', sub:'Sofas, beds, tables - Van & Truck with 2 helpers', img:'https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=400&q=80'},
  {tag:'📄 DOCUMENTS', title:'Confidential Documents', sub:'Contracts, passports, exam papers - sealed & tracked', img:'https://images.unsplash.com/photo-1586953208448-b95a79798f07?w=400&q=80'},
  {tag:'💎 FRAGILE', title:'Fragile - Handled With Care', sub:'Glass, electronics, cakes - extra padding + insurance', img:'https://images.unsplash.com/photo-1587293852726-70cdb56c2866?w=400&q=80'},
  {tag:'🛍️ SHOPPING', title:'Shop & Drop', sub:'We buy from your shop and deliver same day', img:'https://images.unsplash.com/photo-1607082348824-0a96f2a4b9da?w=400&q=80'},
];
let cur=0, timer;
function showSlide(n){
  cur=(n+SLIDES.length)%SLIDES.length;
  document.querySelectorAll('.slide').forEach((s,i)=>s.classList.toggle('active',i===cur));
  document.getElementById('slideTag').innerText=SLIDES[cur].tag;
  document.getElementById('slideTitle').innerText=SLIDES[cur].title;
  document.getElementById('slideSub').innerText=SLIDES[cur].sub;
  document.querySelectorAll('.dot').forEach((d,i)=>d.classList.toggle('active',i===cur));
  document.querySelectorAll('.gallery img').forEach((g,i)=>g.classList.toggle('active',i===cur));
}
function nextSlide(){showSlide(cur+1);resetTimer();}
function prevSlide(){showSlide(cur-1);resetTimer();}
function resetTimer(){clearInterval(timer);timer=setInterval(()=>showSlide(cur+1),5000);}
// Build dots + gallery
document.getElementById('dots').innerHTML=SLIDES.map((_,i)=>`<div class="dot ${i===0?'active':''}" onclick="showSlide(${i});resetTimer()"></div>`).join('');
document.getElementById('gallery').innerHTML=SLIDES.map((s,i)=>`<img src="${s.img}" onclick="showSlide(${i});resetTimer()" title="${s.title}">`).join('');
resetTimer();

// ===== APP LOGIC (same as v2) =====
let selectedVehicle='Bike', selectedSpecial='Normal', selectedDriver=null, currentOrderId=null, currentAmount=0, myDriverId=1;
const VEHICLES={Bike:{icon:'🛵',desc:'Documents, small'},Car:{icon:'🚗',desc:'Boxes, groceries'},Van:{icon:'🚐',desc:'Furniture, bulk'},Truck:{icon:'🚚',desc:'House moving'}};
const SPECIALS=['Normal','Fragile','Food / Cold','Urgent - Express','Confidential Documents'];
function render(){
  document.getElementById('vehicleGrid').innerHTML=Object.keys(VEHICLES).map(v=>`<div class="vehicle ${v===selectedVehicle?'active':''}" onclick="selectVehicle('${v}')"><div style="font-size:28px">${VEHICLES[v].icon}</div><b>${v}</b><br><small>${VEHICLES[v].desc}</small></div>`).join('');
  document.getElementById('specialChips').innerHTML=SPECIALS.map(s=>`<div class="chip ${s===selectedSpecial?'active':''}" onclick="selectSpecial('${s}')">${s}</div>`).join('');
  updatePrice();
}
function selectVehicle(v){selectedVehicle=v;render();} function selectSpecial(s){selectedSpecial=s;render();}
function updatePrice(){
  const d=parseFloat(document.getElementById('distance').value||0);
  fetch('/price?vehicle='+selectedVehicle+'&distance='+d+'&special='+encodeURIComponent(selectedSpecial)).then(r=>r.json()).then(j=>{
    document.getElementById('price').innerText='$'+j.price.toFixed(2); document.getElementById('priceDetail').innerText=j.detail;
    const offer=parseFloat(document.getElementById('offer').value||0);
    document.getElementById('offerDisplay').innerText='$'+offer;
    document.getElementById('offerMsg').innerText=offer>=j.price*0.8?'✅ Good offer':'⚠️ Low - drivers may counter';
  });
}
['distance','offer'].forEach(id=>document.getElementById(id).addEventListener('input',updatePrice));
function findDrivers(){
  fetch('/drivers?vehicle='+selectedVehicle).then(r=>r.json()).then(drivers=>{
    document.getElementById('driverCard').classList.remove('hidden');
    document.getElementById('driverList').innerHTML=drivers.map(d=>`<div class="driver" id="drv${d.id}" onclick="selectDriver(${d.id})"><div class="avatar">${d.img}</div><div style="flex:1"><b>${d.name}</b> ⭐ ${d.rating}<br><small>${d.vehicle} • ${d.plate} • ETA ${d.eta}</small></div><button style="background:#a8ff00;border:none;padding:8px 14px;border-radius:20px;font-weight:bold">Select</button></div>`).join('');
  });
}
function selectDriver(id){selectedDriver=id; document.querySelectorAll('.driver').forEach(e=>e.classList.remove('active')); document.getElementById('drv'+id).classList.add('active');}
function confirmOrder(){
  if(!selectedDriver){alert('Select driver first');return;}
  const body={pickup:document.getElementById('pickup').value,dropoff:document.getElementById('dropoff').value,distance:document.getElementById('distance').value,item:document.getElementById('item').value,vehicle:selectedVehicle,special:selectedSpecial,offer:document.getElementById('offer').value,driver_id:selectedDriver};
  fetch('/order',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)}).then(r=>r.json()).then(j=>{
    currentOrderId=j.order_id; currentAmount=j.final_price;
    document.getElementById('orderResult').innerHTML=`<div class="success">🎉 Order <b>${j.order_id}</b> created!</div>`;
    document.getElementById('paymentCard').classList.remove('hidden');
    document.getElementById('payOrderId').innerText=j.order_id; document.getElementById('payAmount').innerText='$'+j.final_price;
  });
}
function payEcoCash(){
  const num=document.getElementById('ecocashNumber').value, pin=document.getElementById('ecocashPin').value;
  if(pin!=='1234'){document.getElementById('payResult').innerHTML='<div style="background:#ffe0e0;padding:12px;border-radius:12px;margin-top:10px">❌ Wrong PIN (Demo PIN is 1234)</div>';return;}
  fetch('/pay_ecocash',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({order_id:currentOrderId,number:num,amount:currentAmount,method:'EcoCash'})}).then(r=>r.json()).then(j=>{
    document.getElementById('payResult').innerHTML=`<div class="success">✅ EcoCash Paid! Ref: ${j.ref} • $${j.amount} from ${num}</div>`;
  });
}
function payCash(){
  fetch('/pay_ecocash',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({order_id:currentOrderId,number:'CASH',amount:currentAmount,method:'Cash'})}).then(r=>r.json()).then(j=>{
    document.getElementById('payResult').innerHTML=`<div class="success">✅ Cash on Delivery - Pay $${j.amount} to driver</div>`;
  });
}
function switchDriver(){myDriverId=parseInt(document.getElementById('driverSelect').value); const names={1:'Tawanda M. - Bike',2:'Chipo N. - Car',3:'Farai K. - Van',4:'Rutendo S. - Truck'}; document.getElementById('driverName').innerText=names[myDriverId]; loadPending();}
function loadPending(){
  fetch('/pending?driver_id='+myDriverId).then(r=>r.json()).then(data=>{
    document.getElementById('driverEarnings').innerText='$'+data.earnings.toFixed(2); document.getElementById('driverTrips').innerText=data.trips_today;
    document.getElementById('pendingList').innerHTML=data.pending.length?data.pending.map(o=>`<div style="border:1px solid #eee;border-radius:14px;padding:12px;margin-top:10px"><b>${o.order_id}</b> <span class="badge b-pending">${o.status}</span><br><b>${o.item}</b> - ${o.special}<br><small>${o.pickup} → ${o.dropoff} | ${o.distance}km | ${o.vehicle}</small><br><b>$${o.final_price}</b> <small>You earn: $${(o.final_price*0.85).toFixed(2)}</small><br><button class="btn btn-green" onclick="driverAccept('${o.order_id}')">✅ ACCEPT</button></div>`).join(''):'<p>No new requests.</p>';
    document.getElementById('activeList').innerHTML=data.active.length?data.active.map(o=>`<div style="border:1px solid #111;border-radius:14px;padding:12px;margin-top:10px"><b>${o.order_id}</b> - ${o.item}<br><span class="badge b-pending">${o.status}</span><br><button class="btn btn-black" onclick="updateStatus('${o.order_id}','Picked Up')">📦 MARK PICKED UP</button><button class="btn btn-green" onclick="updateStatus('${o.order_id}','Delivered')">✅ MARK DELIVERED</button></div>`).join(''):'<p>No active delivery.</p>';
  });
}
function driverAccept(id){fetch('/driver_accept',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({order_id:id,driver_id:myDriverId})}).then(r=>r.json()).then(j=>{alert(j.message);loadPending();});}
function updateStatus(id,st){fetch('/update_status',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({order_id:id,status:st})}).then(r=>r.json()).then(j=>{alert(j.message);loadPending();loadOrders();});}
function showTab(name,el){document.querySelectorAll('.tab').forEach(t=>t.classList.remove('active'));el.classList.add('active');['book','driver','orders'].forEach(t=>document.getElementById('tab-'+t).classList.toggle('hidden',t!==name));if(name==='driver')loadPending();if(name==='orders')loadOrders();}
function loadOrders(){fetch('/orders').then(r=>r.json()).then(list=>{document.getElementById('ordersList').innerHTML=list.length?list.map(o=>`<div style="border-bottom:1px solid #eee;padding:12px 0"><b>${o.order_id}</b> <span class="badge b-pending">${o.status}</span> <span class="badge" style="background:#e0e0ff">${o.payment||'Unpaid'}</span><br>${o.item} - ${o.special}<br><small>${o.pickup} → ${o.dropoff} | ${o.vehicle} | ${o.driver}</small><br><b>$${o.final_price}</b></div>`).join(''):'<p>No orders yet.</p>';});}
render(); loadPending();
</script></body></html>
"""

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _json(self, obj):
        b=json.dumps(obj).encode(); self.send_response(200); self.send_header("Content-Type","application/json"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        p=urlparse(self.path)
        if p.path=="/":
            self.send_response(200); self.send_header("Content-Type","text/html"); self.end_headers(); self.wfile.write(HTML.encode())
        elif p.path=="/price":
            q=parse_qs(p.query); self._json({"price":calc_price(q.get("vehicle",["Bike"])[0], float(q.get("distance",["5"])[0]), q.get("special",["Normal"])[0]), "detail":f"{q.get('vehicle',['Bike'])[0]} • {q.get('distance',['5'])[0]}km"})
        elif p.path=="/drivers":
            q=parse_qs(p.query); v=q.get("vehicle",["Bike"])[0]; self._json([d for d in DRIVERS if d["vehicle"]==v] or DRIVERS[:2])
        elif p.path=="/orders":
            self._json(ORDERS)
        elif p.path=="/pending":
            q=parse_qs(p.query); did=int(q.get("driver_id",["1"])[0]); drv=next(d for d in DRIVERS if d["id"]==did)
            pending=[o for o in ORDERS if o["status"]=="Pending" and o["vehicle"]==drv["vehicle"]]
            active=[o for o in ORDERS if o["status"] in ("Accepted","Picked Up") and o.get("driver_id")==did]
            delivered=[o for o in ORDERS if o["status"]=="Delivered" and o.get("driver_id")==did]
            self._json({"pending":pending,"active":active,"earnings":round(sum(o["final_price"]*0.85 for o in delivered),2),"trips_today":len(delivered)})
        else:
            self.send_response(404); self.end_headers()
    def do_POST(self):
        length=int(self.headers.get("Content-Length",0)); data=json.loads(self.rfile.read(length).decode()) if length else {}
        if self.path=="/order":
            driver=next((d for d in DRIVERS if d["id"]==int(data.get("driver_id",1))), DRIVERS[0])
            final=calc_price(data.get("vehicle","Bike"), float(data.get("distance",5)), data.get("special","Normal"))
            offer=float(data.get("offer",final)); final_price=round(max(offer, final*0.8) if offer<final else offer,2)
            order={"order_id":f"SD-{random.randint(1000,9999)}","pickup":data.get("pickup"),"dropoff":data.get("dropoff"),"distance":data.get("distance"),"item":data.get("item"),"vehicle":data.get("vehicle"),"special":data.get("special"),"offer":offer,"final_price":final_price,"status":"Pending","driver":driver["name"],"driver_id":int(data.get("driver_id",1)),"payment":"Unpaid"}
            ORDERS.append(order); self._json({"order_id":order["order_id"],"driver":driver["name"],"eta":driver["eta"],"final_price":final_price})
        elif self.path=="/pay_ecocash":
            order=next((o for o in ORDERS if o["order_id"]==data.get("order_id")), None)
            ref=f"ECO{random.randint(100000,999999)}"
            if order: order["payment"]=f"Paid via {data.get('method')} - Ref {ref}"
            self._json({"success":True,"ref":ref,"amount":data.get("amount")})
        elif self.path=="/driver_accept":
            order=next((o for o in ORDERS if o["order_id"]==data.get("order_id")), None)
            if order: order["status"]="Accepted"; order["driver_id"]=int(data.get("driver_id"))
            self._json({"message":f"Accepted {data.get('order_id')}!"})
        elif self.path=="/update_status":
            order=next((o for o in ORDERS if o["order_id"]==data.get("order_id")), None)
            if order: order["status"]=data.get("status")
            self._json({"message":f"Updated to {data.get('status')}"})
        else:
            self.send_response(404); self.end_headers()

if __name__=="__main__":
    print("SwiftDrop v3 running at http://localhost:8000")
    HTTPServer(("0.0.0.0",8000), Handler).serve_forever()