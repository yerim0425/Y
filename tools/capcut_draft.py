# CapCut draft generator (pyJianYingDraft). Builds a draft folder with video, caption and title tracks from an .ass file.
# Usage: edit ROOT/NAME/VID/ass path below, then: python3 -I tools/capcut_draft.py
import pyJianYingDraft as d, json, os, re, shutil
from pyJianYingDraft import trange, tim
ROOT='/tmp/claude-0/s/545960317886/scratchpad/drafts'; NAME='소비결산템_5가지'
VID='/tmp/claude-0/s/545960317886/scratchpad/dl/user_edit.mov'
df=d.DraftFolder(ROOT)
s=df.create_draft(NAME,1080,1920,30,allow_replace=True)
s.append_tracks([d.TrackSpec(d.TrackType.video),d.TrackSpec(d.TrackType.text,'자막'),d.TrackSpec(d.TrackType.text,'썸네일문구1'),d.TrackSpec(d.TrackType.text,'썸네일문구2')])
vm=d.VideoMaterial(VID)
s.add_segment(d.VideoSegment(vm,trange(0,vm.duration)))
ass=open('/home/user/Y/output/consumption_top5_2026_final_subtitles.ass',encoding='utf-8').read().splitlines()
def t(x):
  h,m,sec=x.split(':');return int(h)*3600+int(m)*60+float(sec)
Y=lambda px: -(px-960)/960
cap_style=d.TextStyle(size=6.0,color=(1,1,1),align=1)
border=d.TextBorder(color=(0,0,0),width=15.0)
shadow=d.TextShadow(color=(0,0,0),alpha=0.55,distance=3.0)
LAV=[198/255,179/255,1.0]
spans={}
for l in ass:
  if not l.startswith('Dialogue:'): continue
  p=l.split(',',9);st=p[3]
  if st not in('A_Body','H_Hook'): continue
  a,b=t(p[1]),t(p[2])
  raw=p[9]
  if st=='A_Body':
    txt=re.sub(r'\{[^}]*\}','',raw)
    seg=d.TextSegment(txt,trange(f'{a}s',f'{b-a:.3f}s'),style=cap_style,border=border,shadow=shadow,clip_settings=d.ClipSettings(transform_y=Y(1170)))
    s.add_segment(seg,'자막')
  else:
    y=int(re.search(r'pos\(540,(\d+)\)',raw).group(1))
    parts=re.split(r'(\{[^}]*\})',raw);txt='';lav=False;rng=[]
    for q in parts:
      if q.startswith('{'):
        if 'FFB3C6' in q: lav=True
        elif 'FFFFFF' in q: lav=False
      else:
        if lav and q: rng.append((len(txt),len(txt)+len(q)))
        txt+=q
    size=9.0 if y<1200 else 14.0
    seg=d.TextSegment(txt,trange(f'{a}s',f'{b-a:.3f}s'),style=d.TextStyle(size=size,bold=True,color=(1,1,1),align=1),border=d.TextBorder(color=(0.19,0.19,0.19),width=10.0),shadow=d.TextShadow(color=(0,0,0),alpha=0.6,distance=3.0),clip_settings=d.ClipSettings(transform_y=Y(y)))
    s.add_segment(seg,'썸네일문구1' if y<1200 else '썸네일문구2');spans[seg.material_id]=rng
s.save()
dp=os.path.join(ROOT,NAME)
c=json.load(open(f'{dp}/draft_content.json',encoding='utf-8'))
# lavender ranges
for m in c['materials']['texts']:
  if m['id'] in spans and spans[m['id']]:
    cj=json.loads(m['content']);base=cj['styles'][0];n=len(cj['text']);cuts=sorted({0,n,*[x for r in spans[m['id']] for x in r]})
    new=[]
    for i in range(len(cuts)-1):
      s0,s1=cuts[i],cuts[i+1];st=json.loads(json.dumps(base));st['range']=[s0,s1]
      if any(r[0]<=s0 and s1<=r[1] for r in spans[m['id']]): st['fill']['content']['solid']['color']=LAV
      new.append(st)
    cj['styles']=new;m['content']=json.dumps(cj,ensure_ascii=False)
# portable media path inside the draft folder
PH='##_draftpath_placeholder_0E685133-18CE-45ED-8CB8-2904A212EC80_##'
for v in c['materials']['videos']:
  v['path']=f'{PH}/materials/user_edit.mov'
js=json.dumps(c,ensure_ascii=False,indent=2)
open(f'{dp}/draft_content.json','w',encoding='utf-8').write(js)
open(f'{dp}/draft_info.json','w',encoding='utf-8').write(js)
os.makedirs(f'{dp}/materials',exist_ok=True)
print(os.listdir(dp), len(c['tracks']), [len(t['segments']) for t in c['tracks']], c['duration'])
