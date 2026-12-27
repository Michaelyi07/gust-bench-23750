import sys,bpy,math
sys.stdout.reconfigure(encoding='utf8')
from pathlib import Path
from mathutils import Vector
S=bpy.context.scene;O=bpy.data.objects
mode=sys.argv[-1] if '--' in sys.argv else 'base'
assert bpy.app.version[:3]==(5,0,0) and not list(bpy.utils.blend_paths(absolute=True,packed=False))
assert all(o.data.materials and all(o.data.materials) for o in O if o.type in {'MESH','CURVE','FONT'})
print('NATIVE',bpy.app.version_string,bpy.app.build_hash,len(O),'external=0')
S.frame_set(1)
ctrl=O['Clew_1']
if mode in ('edit','reset'):ctrl.location.x-=.15;bpy.context.view_layer.update()
if mode=='reset':ctrl.location.x+=.15;bpy.context.view_layer.update()
print('CONTROL',round(ctrl.location.x,5))
def point(o,idx):
 v=o.data.vertices
 return (v[idx].co+v[idx+len(v)//2].co)*.5
def get(n):return O[n].evaluated_get(bpy.context.evaluated_depsgraph_get())
mx=0;gap=10;sp=10
assert mode in ("base","edit","reset")
for t in range(1,73):
 S.frame_set(t)
 rows=[];edges=[]
 for j in [1,2]:
  o=get('Canvas_'+str(j));cl=o.modifiers['Crosscut canvas']
  assert cl.collision_settings.use_self_collision and cl.collision_settings.use_collision and not cl.point_cache.is_baked
  assert cl.settings.effector_weights.collection.objects[0].name=='Gust_'+str(j)
  a,b,c=[point(o,k) for k in o['Pins']];p=point(o,o['Probe'])
  d=(p-a).dot((b-a).cross(c-a).normalized())
  x,H=[(-2.25,2.82),(.23,2.24)][j-1]
  err=max((a-Vector((x,0,.58))).length,(b-Vector((x,0,.58+H))).length,(c-get('Clew_'+str(j)).matrix_world.translation).length)
  mx=max(mx,err)
  xs=[v.co.x for v in o.data.vertices];sp=min(sp,min(xs)-x+.13-.066)
  edges.append((min(xs),max(xs)))
  assert all(math.isfinite(q) and abs(q)<5 for v in o.data.vertices for q in v.co)
  rows.append([round(v,6) for v in (O['Gust_'+str(j)].field.strength,d,a.x,a.z,b.x,b.z,c.x)])
 gap=min(gap,edges[1][0]-edges[0][1])
 if t==32:
  assert abs(rows[0][1]-(.319144 if mode=='edit' else .147711))<.015
  assert abs(rows[1][1]-.09894)<.012
  assert abs(rows[0][0]-470)<.01 and abs(rows[1][0]-385.4)<.01
  assert abs(rows[0][-1]-(-.35 if mode=='edit' else -.2))<.0001
 if t in (1,16,28,32,36,48,54,72):print('SAMPLE',t,*rows,flush=True)
print('LIMITS pinErrorMax, minGap, sparXClearance',round(mx,7),round(gap,6),round(sp,6),flush=True)
assert mx<.0001 and gap>.2 and sp>.01
