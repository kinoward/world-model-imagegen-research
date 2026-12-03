import json, math, sys
geo=json.load(open('geo.json')); C=geo['center']
def qmul(a,b):
    ax,ay,az,aw=a; bx,by,bz,bw=b
    return [aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz]
def qaxis(ax,deg):
    s=math.sin(math.radians(deg)/2); return [ax[0]*s,ax[1]*s,ax[2]*s,math.cos(math.radians(deg)/2)]
def cam(yaw,R,fx,pitch=-12):
    y,p=math.radians(yaw),math.radians(-pitch)
    pos=[C[0]+R*math.cos(p)*math.sin(y), C[1]+R*math.sin(p), C[2]+R*math.cos(p)*math.cos(y)]
    q=qmul(qaxis([0,1,0],yaw),qaxis([1,0,0],pitch))
    return {"intrinsics":{"width":720,"height":1280,"fx":fx,"fy":fx,"cx":360,"cy":640},
            "extrinsics":{"position":[round(v,5) for v in pos],"quaternion":[round(v,6) for v in q],"coordinateSystem":"rub"}}
def ctx_frames(ops):
    g=json.load(open('gen.json')); c0=json.loads(json.dumps(g['contextFrames'][0])); c0['depth']={'depthAsset':{'assetId':open('ctx_depth_scaled.asset').read().strip()}}; fr=[c0]
    for op in ops:
        for f in json.load(open(op))['response']['frames']:
            fr.append({"imageAsset":{"assetId":f['imageAsset']['assetId']},"camera":f['camera'],"depth":{"depthAsset":{"assetId":f['depth']['depthAsset']['assetId']}}})
    return fr
if __name__=="__main__":
    stage=sys.argv[1]
    prompt=json.load(open('gen.json'))['prompt']
    if stage=="a":
        plan=[(-45,.55,1100),(45,.55,1100),(-70,.50,1000),(70,.50,1000),(-95,.45,900),(95,.45,900)]; ops=['gen_op.json']
    else:
        plan=[(-125,.40,800),(125,.40,800),(-155,.28,560),(155,.28,560),(180,.27,540)]; ops=['gen_op.json','gen_a_op.json']
    req={"contextFrames":ctx_frames(ops),"targetCameras":[cam(*p) for p in plan],"returnDepth":True,"prompt":prompt,"enhancePrompt":False}
    json.dump(req,open(f'gen_{stage}.json','w'),indent=1)
    print(len(req['contextFrames']),'context,',len(plan),'targets')
    for p,t in zip(plan,req['targetCameras']): print(p, t['extrinsics']['position'])
