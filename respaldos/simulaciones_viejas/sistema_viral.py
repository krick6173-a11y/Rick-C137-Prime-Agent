import os,json,random,datetime,argparse
NICHOS={
 'insurance':{'rpm':'$15-40','temas':['car insurance mistakes US','home insurance claim denied reasons','life insurance scams to avoid'],'keywords':'insurance,money,finance US'},
 'legal':{'rpm':'$20-45','temas':['small claims court mistakes','tenant rights US','contract clauses that cost you'],'keywords':'legal rights,US law,money'},
 'saas':{'rpm':'$12-35','temas':['AI tools that replace expensive software','best SaaS for freelancers 2025','software subscriptions wasting money'],'keywords':'SaaS,AI tools,software review'},
 'finance':{'rpm':'$15-38','temas':['credit card mistakes costing Americans','retirement savings errors after 40','bank fees you can legally avoid'],'keywords':'personal finance,money US,investing basics'}
}
HOOKS=['Stop! This mistake is costing you thousands.','Nobody tells Americans this about money.','If you do this, you are overpaying.','Watch this before you sign anything.','This $10 trick saves $1000s yearly.']
def guion(nicho,tema):
 h=random.choice(HOOKS)
 escenas=[h+' '+tema.title()+'.','Here is what actually happens, step by step, with real examples.','Mistake one: most people trust the first offer and lose leverage.','Mistake two: ignoring the fine print that advertisers hope you skip.','Mistake three: paying for premium features you never use.','Do this instead: compare, document, and use the free official resources.','Save this video. Share it with someone who needs it.','Follow for daily money decisions that actually pay. Educational only, not financial advice.']
 return escenas
def metadata(nicho,tema,escenas):
 return {'title':tema.title()+' | Money Mistakes US UK','description':'Educational breakdown: '+tema+'. High-value decisions explained simply. Not financial or legal advice. #money #finance #insurance','hashtags':['#shorts','#money','#finance','#us','#uk'],'keywords':NICHOS[nicho]['keywords'],'nicho':nicho,'rpm_estimado':NICHOS[nicho]['rpm'],'fecha':datetime.datetime.utcnow().isoformat(),'plataformas':['YouTube Shorts','TikTok','Instagram Reels','Facebook Reels']}
def voz(texto,ruta):
 try:
  from gtts import gTTS
  gTTS(texto,lang='en').save(ruta)
  return ruta
 except Exception as e:
  open(ruta.replace('.mp3','.txt'),'w').write(texto)
  return ruta.replace('.mp3','.txt')
def video(audio,hook,ruta):
 try:
  from moviepy.editor import AudioFileClip,ColorClip,CompositeVideoClip,TextClip
  a=AudioFileClip(audio)
  bg=ColorClip(size=(1080,1920),color=(10,10,30),duration=a.duration)
  txt=TextClip(hook,fontsize=70,color='white',size=(900,None),method='caption',font='Arial-Bold')
  txt=txt.set_position('center').set_duration(a.duration)
  CompositeVideoClip([bg,txt]).write_videofile(ruta,fps=24,codec='libx264',audio=audio)
 except Exception as e:
  open(ruta.replace('.mp4','.txt'),'w').write('VIDEO PENDIENTE: instala moviepy. Hook: '+hook+' Audio: '+audio+' Error: '+str(e))
  return ruta.replace('.mp4','.txt')
 return ruta
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--nicho',default='insurance',choices=list(NICHOS.keys()))
 p.add_argument('--cantidad',type=int,default=3)
 args=p.parse_args()
 os.makedirs('output/scripts',exist_ok=True)
 os.makedirs('output/videos',exist_ok=True)
 os.makedirs('output/metadata',exist_ok=True)
 idx=[]
 for i in range(args.cantidad):
  tema=random.choice(NICHOS[args.nicho]['temas'])
  esc=guion(args.nicho,tema)
  texto=' '.join(esc)
  base=f'output/scripts/{args.nicho}_{i}_{datetime.date.today()}'
  open(base+'.json','w').write(json.dumps({'tema':tema,'escenas':esc},indent=2))
  audio=voz(texto,base+'.mp3')
  vid=video(audio,esc[0],f'output/videos/{args.nicho}_{i}.mp4')
  meta=metadata(args.nicho,tema,esc)
  meta['video']=vid
  meta['audio']=audio
  open(f'output/metadata/{args.nicho}_{i}.json','w').write(json.dumps(meta,indent=2))
  idx.append(meta)
  print('OK',vid,meta['title'])
 open('output/metadata/cola_publicacion.json','w').write(json.dumps(idx,indent=2))
 print('SISTEMA LISTO: sube a YouTube/TikTok/Reels/FB o conecta N8N webhook')
if __name__=='__main__':
 main()
