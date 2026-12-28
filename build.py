import json,os,sys
from urllib.parse import quote
from PIL import Image,ImageDraw,ImageFont
BASE=sys.argv[1].rstrip('/'); FONT=sys.argv[2]
CAT="https://7a82163c306e-stremio-netflix-catalog-addon.baby-beamup.club/bmZ4LGRucCxhbXAsaGJtLGF0cCxjcGQ6OkZSOjE3OTg0OTI4MjAyNjc6MDowOg%3D%3D/manifest.json"
P=[("netflix","Netflix","nfx","#B00610","#1a0204"),("disney","Disney+","dnp","#0b3fa8","#020a2b"),("prime","Prime Video","amp","#0089c4","#04202e"),
("appletv","Apple TV+","atp","#4a4a4f","#0a0a0b"),("hbomax","HBO Max","hbm","#6a1fc9","#12042b"),("canal","Canal+","cpd","#2b2b2b","#000000")]
def w(p,o):
    os.makedirs(os.path.dirname(p) or '.',exist_ok=True); json.dump(o,open(p,'w'),ensure_ascii=False,indent=1)
def rgb(h): return tuple(int(h[i:i+2],16) for i in(1,3,5))
def img(p,name,a,b,W,H,size):
    a,b=rgb(a),rgb(b); im=Image.new('RGB',(W,H)); d=ImageDraw.Draw(im)
    for y in range(H): d.line([(0,y),(W,y)],fill=tuple(int(a[i]+(b[i]-a[i])*y/H) for i in range(3)))
    if name: d.text((W/2,H/2),name,font=ImageFont.truetype(FONT,size),fill='white',anchor='mm')
    os.makedirs('img',exist_ok=True); im.save(p,optimize=True)
metas=[]
for id,n,c,a,b in P:
    img(f'img/{id}.png',n,a,b,640,360,84); img(f'img/{id}-fond.png','',a,b,1280,720,10)
    prev=dict(id=f'tuile_{id}',type='movie',name=n,poster=f'{BASE}/img/{id}.png',posterShape='landscape',background=f'{BASE}/img/{id}-fond.png',description=f'Films et séries disponibles sur {n} en France.')
    metas.append(prev)
    u=lambda t:f'stremio:///discover/{quote(CAT,safe="")}/{t}/{c}'
    links=[dict(name=l,category='Ouvrir',url=u(t)) for l,t in(('Films','movie'),('Séries','series'))]
    w(f'meta/movie/tuile_{id}.json',{'meta':{**prev,'links':links}})
    w(f'stream/movie/tuile_{id}.json',{'streams':[dict(name=n,title=l['name'],description=l['name'],externalUrl=l['url']) for l in links]})
w('catalog/movie/plateformes.json',{'metas':metas})
w('manifest.json',dict(id='perso.tuiles.plateformes',version='1.0.0',name='Tuiles plateformes',description='Une tuile par plateforme, qui ouvre son catalogue.',
 resources=['catalog',dict(name='meta',types=['movie'],idPrefixes=['tuile_']),dict(name='stream',types=['movie'],idPrefixes=['tuile_'])],types=['movie'],idPrefixes=['tuile_'],
 catalogs=[dict(type='movie',id='plateformes',name='Plateformes')]))
