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
CINE="https://v3-cinemeta.strem.io/manifest.json"
P.append(("autres","Autres",None,"#0f7a55","#03251a"))
os.makedirs('addon',exist_ok=True); os.chdir('addon')
for id,n,c,a,b in P:
    img(f'img/{id}.png',n,a,b,640,360,84); img(f'img/{id}-fond.png','',a,b,1280,720,10)
for t,k,l in (('movie','films','Films'),('series','series','Séries')):
    metas=[]
    for id,n,c,a,b in P:
        tid=f'tuile_{k}_{id}'
        # Type "movie" partout : la page s'ouvre alors directement sur le lien du catalogue.
        m=dict(id=tid,type='movie',name=n,poster=f'{BASE}/img/{id}.png',posterShape='landscape',background=f'{BASE}/img/{id}-fond.png',
          description=f'{l} disponibles sur {n} en France.' if c else f'{l} populaires, toutes plateformes confondues.')
        metas.append(m)
        url=f'stremio:///discover/{quote(CAT if c else CINE,safe="")}/{t}/{c or "top"}'
        w(f'meta/movie/{tid}.json',{'meta':{**m,'links':[dict(name=f'Voir les {l.lower()}',category='Ouvrir',url=url)]}})
        w(f'stream/movie/{tid}.json',{'streams':[dict(name=n,title=f'Voir les {l.lower()}',description=f'Voir les {l.lower()}',externalUrl=url)]})
    w(f'catalog/{t}/plateformes-{k}.json',{'metas':metas})
w('manifest.json',dict(id='perso.tuiles.plateformes',version='1.1.0',name='Tuiles plateformes',description='Films et séries, une tuile par plateforme.',
 resources=['catalog',dict(name='meta',types=['movie'],idPrefixes=['tuile_']),dict(name='stream',types=['movie'],idPrefixes=['tuile_'])],types=['movie','series'],idPrefixes=['tuile_'],
 catalogs=[dict(type='movie',id='plateformes-films',name='Plateformes'),dict(type='series',id='plateformes-series',name='Plateformes')]))
