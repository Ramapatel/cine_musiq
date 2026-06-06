# Write improved minimal version
new_html = """<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<title>CineMusiq</title>
<script src="https://cdn.tailwindcss.com"></script>
<link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
<style>
body{background:linear-gradient(135deg,#667eea,#764ba2);min-height:100vh;font-family:system-ui}
.glass{background:rgba(255,255,255,0.95);backdrop-filter:blur(10px);border-radius:20px;box-shadow:0 8px 32px rgba(31,38,135,0.37);padding:32px}
.btn{background:linear-gradient(135deg,#667eea,#764ba2);color:white;padding:14px 32px;border-radius:12px;border:none;cursor:pointer;font-weight:600}
.btn:hover{transform:translateY(-2px);box-shadow:0 6px 20px rgba(102,126,234,0.5);transition:0.3s}
.card{background:white;border-radius:16px;padding:24px;margin-bottom:16px;transition:0.3s;box-shadow:0 2px 10px rgba(0,0,0,0.08)}
.card:hover{box-shadow:0 8px 25px rgba(0,0,0,0.15);transform:translateY(-4px)}
.badge{display:inline-block;padding:6px 14px;border-radius:20px;font-size:12px;font-weight:600;margin:4px}
.example{background:white;padding:14px;border-radius:10px;cursor:pointer;margin-bottom:10px;transition:0.2s;border:2px solid transparent}
.example:hover{border-color:#667eea;transform:translateX(5px)}
textarea{width:100%;padding:16px;border-radius:12px;border:2px solid #e5e7eb;outline:none}
textarea:focus{border-color:#667eea}
</style>
</head>
<body class="p-8">
<div class="max-w-7xl mx-auto">
  <div class="glass text-center mb-8">
    <div style="font-size:60px">🎬</div>
    <h1 class="text-5xl font-bold mb-3" style="background:linear-gradient(135deg,#667eea,#764ba2);-webkit-background-clip:text;-webkit-text-fill-color:transparent">CineMusiq</h1>
    <p class="text-gray-600 text-lg">Federated Movie + Music Query System</p>
    <div class="mt-4">
      <span class="badge" style="background:#e0e7ff;color:#4f46e5"><i class="fas fa-database"></i> 3 Databases</span>
      <span class="badge" style="background:#e0e7ff;color:#4f46e5"><i class="fas fa-brain"></i> AI Powered</span>
      <span class="badge" style="background:#dcfce7;color:#16a34a"><i class="fas fa-spell-check"></i> Fuzzy Matching</span>
    </div>
  </div>
  <div class="grid grid-cols-1 lg:grid-cols-4 gap-8">
    <div>
      <div class="glass">
        <h3 class="font-bold mb-4 text-lg"><i class="fas fa-lightbulb text-yellow-500"></i> Examples</h3>
        <div class="example" onclick="setQuery('vicky kaushal all movie name')">
          <div class="text-sm font-bold text-gray-700">Movie Names</div>
          <div class="text-xs text-gray-500">vicky kaushal all movie name</div>
        </div>
        <div class="example" onclick="setQuery('tell me about Chhaava')">
          <div class="text-sm font-bold text-gray-700">Full Details</div>
          <div class="text-xs text-gray-500">tell me about Chhaava</div>
        </div>
        <div class="example" onclick="setQuery('songs from Chhaava')">
          <div class="text-sm font-bold text-gray-700">Song List</div>
          <div class="text-xs text-gray-500">songs from Chhaava</div>
        </div>
        <div class="example" onclick="setQuery('vickey')">
          <div class="text-sm font-bold text-gray-700">Fuzzy Match</div>
          <div class="text-xs text-gray-500">vickey (typo test)</div>
        </div>
      </div>
    </div>
    <div class="lg:col-span-3">
      <div class="glass mb-6">
        <label class="block font-bold mb-3 text-lg"><i class="fas fa-search"></i> Enter Your Query</label>
        <textarea id="query" rows="2" placeholder="Try: 'vicky kaushal all movie name' or 'songs from Chhaava'"></textarea>
        <div class="mt-4 text-right">
          <button class="btn" onclick="search()"><i class="fas fa-search"></i> <span id="btnText">Search</span></button>
        </div>
      </div>
      <div id="results" style="display:none">
        <div class="glass">
          <h2 class="text-2xl font-bold mb-4"><i class="fas fa-film text-purple-500"></i> Results <span id="count" class="badge" style="background:linear-gradient(135deg,#667eea,#764ba2);color:white"></span></h2>
          <div id="cards"></div>
        </div>
      </div>
      <div id="empty" class="glass text-center">
        <div style="font-size:80px;color:#d1d5db;margin-bottom:20px"><i class="fas fa-search"></i></div>
        <h3 class="text-2xl font-bold text-gray-700 mb-2">Start Searching</h3>
        <p class="text-gray-500">Enter a query above or click an example</p>
      </div>
    </div>
  </div>
</div>
<script>
function setQuery(t){document.getElementById('query').value=t;document.getElementById('query').focus()}
async function search(){
  const q=document.getElementById('query').value.trim();
  if(!q){alert('Please enter a query');return}
  document.getElementById('btnText').textContent='...';
  document.getElementById('empty').style.display='none';
  document.getElementById('results').style.display='none';
  try{
    const r=await fetch('/query',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({q:q})});
    const d=await r.json();
    display(d);
  }catch(e){alert('Error: '+e.message)}
  document.getElementById('btnText').textContent='Search';
}
function display(d){
  const results=d.CineMusiqResult||[];
  document.getElementById('results').style.display='block';
  document.getElementById('count').textContent=results.length+' Found';
  const c=document.getElementById('cards');
  c.innerHTML='';
  if(!results.length){c.innerHTML='<p class="text-center text-gray-500 py-12">No results found</p>';return}
  results.forEach(function(m){
    let h='<div class="card"><h3 class="text-2xl font-bold mb-3" style="color:#4c1d95"><i class="fas fa-film" style="color:#a855f7"></i> '+m.movie_title+'</h3>';
    if(m.release_year)h+='<span class="badge" style="background:#e0e7ff;color:#4f46e5"><i class="fas fa-calendar"></i> '+m.release_year+'</span>';
    if(m.genre)h+='<span class="badge" style="background:#fef3c7;color:#92400e"><i class="fas fa-tag"></i> '+m.genre+'</span>';
    if(m.director)h+='<div class="mt-3"><span class="font-semibold"><i class="fas fa-user-tie" style="color:#6366f1"></i> Director:</span> '+m.director+'</div>';
    if(m.locations&&m.locations.length)h+='<div class="mt-2"><span class="font-semibold"><i class="fas fa-map-marker-alt" style="color:#ef4444"></i> Locations:</span> '+m.locations.join(', ')+'</div>';
    if(m.actors&&m.actors.length){
      h+='<div class="mt-3"><span class="font-semibold block mb-2"><i class="fas fa-users" style="color:#10b981"></i> Cast:</span><div class="flex flex-wrap gap-2">';
      m.actors.forEach(function(a){h+='<span class="badge" style="background:#dcfce7;color:#16a34a">'+a+'</span>'});
      h+='</div></div>';
    }
    if(m.songs&&m.songs.length){
      h+='<div class="mt-3"><span class="font-semibold block mb-2"><i class="fas fa-music" style="color:#ec4899"></i> Songs:</span><ul class="list-disc list-inside ml-4">';
      m.songs.forEach(function(s){h+='<li>'+( typeof s==='string'?s:s.song_title)+'</li>'});
      h+='</ul></div>';
    }
    h+='</div>';
    c.innerHTML+=h;
  });
}
</script>
</body>
</html>"""

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(new_html)

print('SUCCESS: New improved UI created!')
print('Backup: index_old.html')
