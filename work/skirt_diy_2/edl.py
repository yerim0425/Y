import subprocess,json
END=67.4
S=[(0.00,[(1315,0.5),(1264,36),(1261,10),(1264,60)]),
(3.78,[(1265,11),(1264,48),(1264,70),(1264,88)]),
(7.62,[(1263,8.5),(1261,14),(1263,17)]),
(11.14,[(1265,0.5),(1265,4),(1265,8)]),
(14.14,[(1315,1.2),(1264,24)]),
(16.18,[(1264,59),(1264,66),(1264,76),(1264,82),(1263,34),(1268,0.5)]),
(22.80,[(1266,1),(1264,12),(1266,5),(1267,17),(1264,20)]),
(28.02,[(1267,24),(1264,30),(1266,7.5),(1264,40),(1267,34),(1264,3)]),
(34.54,[(1266,8.3),(1267,51),(1267,68)]),
(37.42,[(1267,85),(1268,3),(1268,12),(1268,24),(1263,34.5)]),
(41.82,[(1262,3),(1262,20),(1271,0.5)]),
(44.60,[(1270,1),(1269,8),(1302,0.3),(1302,3)]),
(48.86,[(1279,0.5),(1279,5.5),(1279,9.5),(1278,10)]),
(53.20,[(1280,1),(1280,18),(1281,0.5),(1285,2)]),
(56.72,[(1279,2.8),(1288,5),(1285,17)]),
(59.18,[(1281,7.6),(1281,15),(1280,6),(1291,29),(1291,36)]),
(64.20,[(1286,7),(1264,45),(1261,20)])]
cuts=[];shots=[]
for i,(t0,L) in enumerate(S):
  t1=S[i+1][0] if i+1<len(S) else END
  for k,(c,src) in enumerate(L):
    a=t0+(t1-t0)*k/len(L);cuts.append(round(a*30));shots.append((c,src))
cuts.append(round(END*30))
import os;os.makedirs('sh',exist_ok=True)
lst=[]
for k,(c,src) in enumerate(shots):
  n=cuts[k+1]-cuts[k]
  o=f'sh/{k:03d}.mp4'
  subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-ss',str(src),'-i',f'px/IMG_{c}.mp4','-frames:v',str(n),'-an','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-r','30',o],check=True)
  lst.append(f"file '{os.path.abspath(o)}'")
open('sh.txt','w').write('\n'.join(lst))
json.dump({'cuts':[c/30 for c in cuts],'shots':shots},open('edl.json','w'))
d=[(cuts[k+1]-cuts[k])/30 for k in range(len(shots))]
print(len(shots),'shots; median %.2f; first10s %d'%(sorted(d)[len(d)//2],sum(1 for c in cuts if 0<c/30<10)))
