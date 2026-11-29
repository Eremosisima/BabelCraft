import json, os
from babelcraft.nbt import load
from babelcraft.converters.structures import _validate_mcstructure

idxp='out/cobbleverse_converted/BP_cobbleverse/structures_java/index.json'
idx=json.load(open(idxp,encoding='utf-8'))
ok=0; bad=0
for it in idx.get('items',[]):
    mcp=it.get('mcstructure')
    if not mcp:
        it['validation']={'ok': False, 'issues':['no mcstructure']}; bad+=1; continue
    path=os.path.join('out/cobbleverse_converted','BP_cobbleverse', mcp.replace('BP/',''))
    try:
        v=load(open(path,'rb').read()).value
        issues=_validate_mcstructure(v)
        it['validation']={'ok': len(issues)==0, 'issues': issues}
        if issues: bad+=1
        else: ok+=1
    except Exception as e:
        it['validation']={'ok': False, 'issues':[f'no se pudo leer/validar: {e!r}']}; bad+=1
idx['validation_ok']=ok; idx['validation_failed']=bad
json.dump(idx, open(idxp,'w',encoding='utf-8'), indent=2, ensure_ascii=False)
rep='out/cobbleverse_converted/BP_cobbleverse/structures_java/conversion_report.json'
if os.path.exists(rep):
    r=json.load(open(rep,encoding='utf-8')); r['validation_ok']=ok; r['validation_failed']=bad
    json.dump(r, open(rep,'w',encoding='utf-8'), indent=2, ensure_ascii=False)
print('ok',ok,'bad',bad)
