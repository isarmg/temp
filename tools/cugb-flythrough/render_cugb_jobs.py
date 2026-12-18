#!/usr/bin/env python3
"""Resumable native Blender render jobs and strict MP4 packaging (Linux).

No source model writes. A completed JPEG is fully decoded before atomic promotion.
Native Cycles launch and ffmpeg commands are recorded in per-batch logs.
"""
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

from PIL import Image
FPS=30
LIMIT=900
FRAME=re.compile(r'frame-(\d{4})\.jpg\Z')


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def write_json(path,data):
    tmp=path.with_name(path.name+'.tmp')
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    tmp.replace(path)


def frame_path(folder,i):
    return folder/f'frame-{i:04d}.jpg'


def jpeg_ok(path,size):
    try:
        with Image.open(path) as im:
            if im.format!='JPEG' or im.size!=size:
                return False
            im.load()
        return True
    except (OSError,ValueError):
        return False


def render_valid(folder,size):
    return {int(m[1]) for p in folder.glob('frame-*.jpg') if (m:=FRAME.fullmatch(p.name))
            and jpeg_ok(p,size)}


def recover(stage,frames,size,known):
    for s in sorted(stage.glob('frame-*.jpg')):
        m=FRAME.fullmatch(s.name)
        if m and 1<=int(m[1])<=LIMIT:
            i=int(m[1])
            if i not in known and jpeg_ok(s,size):
                s.replace(frame_path(frames,i))
                known.add(i)
            else:
                # Confined to this job's scratch folder; never source model or a ref.
                s.unlink()
    return known


def next_batch(done,start,end,batch):
    first=next((i for i in range(start,end+1) if i not in done),None)
    if first is None:
        return None
    last=first
    while last<end and last-first+1<batch and last+1 not in done:
        last+=1
    return first,last


def run_render(a,folder,lock):
    frames,stage,log=(folder/x for x in ('frames','.staging','logs'))
    for p in (frames,stage,log):
        p.mkdir(exist_ok=True)
    blend_sha=digest(a.blend)
    if a.baseline_sha256 and a.baseline_sha256!=blend_sha:
        raise ValueError('Official baseline SHA-256 mismatch')
    spec=dict(format=1,blend_sha256=blend_sha,script_sha256=digest(a.script),
              width=a.width,height=a.height,fps=FPS,engine=a.engine,samples=a.samples,
              native_denoise=a.native_denoise,blender_build=subprocess.check_output(
                  [a.blender,'--version'],text=True).strip(),
              baseline_pinned=not a.accept_new_baseline)
    manifest=folder/'render-manifest.json'
    if manifest.exists():
        if read_json(manifest)!=spec:
            raise ValueError('Model, renderer, Blender build or settings differ: use a new --work folder')
    elif any(frames.iterdir()) or any(stage.iterdir()):
        raise ValueError('Cache exists without a manifest: use a new --work folder')
    else:
        write_json(manifest,spec)
    size=(a.width,a.height)
    cached=render_valid(frames,size)
    recover(stage,frames,size,cached)
    previous=len(cached)
    count=0
    env=os.environ.copy()
    env['OPENBLAS_NUM_THREADS']='1'
    while (run:=next_batch(cached,a.start,a.end,a.batch)) is not None:
        if a.max_batches and count>=a.max_batches:
            break
        first,last=run
        cli=[a.blender,'-b',str(a.blend.resolve()),'-t',str(a.threads),'--python-exit-code','1',
             '--python',str(a.script.resolve()),'--','--frames',str(stage),
             '--start',str(first),'--end',str(last),'--samples',str(a.samples),
             '--threads',str(a.threads),'--width',str(a.width),'--height',str(a.height),
             '--engine',a.engine]
        if a.baseline_sha256:
            cli+=['--baseline-sha256',a.baseline_sha256]
        elif not a.accept_new_baseline:
            cli.append('--expect-baseline')
        if a.native_denoise:
            cli.append('--native-denoise')
        lp=log/f'{first:04d}-{last:04d}-{time.time_ns()}.log'
        t=time.monotonic()
        with lp.open('w',encoding='utf-8') as f:
            f.write(json.dumps(cli)+'\n')
            f.flush()
            print(f'RENDER {first:04d}–{last:04d} => {lp.name}',flush=True)
            rc=subprocess.run(cli,stdout=f,stderr=subprocess.STDOUT,env=env,
                              pass_fds=(lock.fileno(),)).returncode
            f.write(f'\nRESULT {rc}, WALL {time.monotonic()-t:.3f} s\n')
        recover(stage,frames,size,cached)
        missing=[i for i in range(first,last+1) if i not in cached]
        print(f'CHECKPOINT {len(cached)} native frames, batch {time.monotonic()-t:.2f} seconds',flush=True)
        if rc or missing:
            raise RuntimeError(f'Batch failed: exit {rc}, frames missing {missing}; completed JPEGs retained')
        count+=1
    return dict(action='render',cache_preexisting=previous,cache_now=len(cached),
                range_available=sum(i in cached for i in range(a.start,a.end+1)),
                range_expected=a.end-a.start+1,batches_this_run=count)


def verify_video(path,width,height,count):
    txt=subprocess.check_output(['ffprobe','-v','error','-count_frames','-select_streams','v:0',
        '-show_entries','stream=codec_name,width,height,pix_fmt,color_range,color_space,r_frame_rate,nb_read_frames,duration',
        '-of','json',str(path)],text=True)
    streams=json.loads(txt)['streams']
    assert len(streams)==1
    s=streams[0]
    assert s['codec_name']=='h264' and s['pix_fmt']=='yuv420p',s
    assert s['color_range']=='tv' and s['color_space']=='bt709',s
    assert (s['width'],s['height'])==(width,height) and s['r_frame_rate']=='30/1'
    assert int(s['nb_read_frames'])==count and abs(float(s['duration'])-count/FPS)<.001
    return s


def action(a,folder,lock):
    if a.mode=='render':
        return run_render(a,folder,lock)
    spec=read_json(folder/'render-manifest.json')
    size=(spec['width'],spec['height'])
    frames=folder/'frames'
    done=render_valid(frames,size)
    required=set(range(a.start,a.end+1))
    missing=sorted(required-done)
    if a.mode=='status':
        return dict(action='status',range_available=len(required)-len(missing),
                    range_expected=len(required),next_missing=missing[:16])
    if missing:
        raise ValueError(f'Cannot encode an incomplete range. Missing {len(missing)}; first frames {missing[:16]}')
    out=a.output.resolve()
    out.parent.mkdir(parents=True,exist_ok=True)
    if out.exists():
        raise FileExistsError(f'Output already exists: {out}')
    partial=out.with_name(out.stem+'.partial.mp4')
    cli=['ffmpeg','-v','error','-y','-framerate',str(FPS),'-start_number',str(a.start),
         '-i',str(frames/'frame-%04d.jpg'),'-frames:v',str(len(required))]
    # Blender's JPEGs are full-range sRGB. Explicitly rescale to studio-range
    # YUV for playback compatibility rather than just changing the metadata.
    vf=(a.noise_filter+',' if a.noise_filter else '')+'scale=in_range=full:out_range=limited:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p'
    cli+=['-vf',vf,'-c:v','libx264','-preset','medium','-crf',str(a.crf),'-pix_fmt','yuv420p',
          '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','iec61966-2-1',
          '-movflags','+faststart',str(partial)]
    subprocess.run(cli,check=True,pass_fds=(lock.fileno(),))
    probe=verify_video(partial,*size,len(required))
    subprocess.run(['ffmpeg','-v','error','-xerror','-i',str(partial),'-f','null','-'],check=True)
    partial.replace(out)
    return dict(action='encode',output=str(out),sha256=digest(out),source_start=a.start,source_end=a.end,
                noise_filter=a.noise_filter,video=probe)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('mode',choices=('render','encode','status'))
    p.add_argument('--work',required=True,type=Path)
    p.add_argument('--blend',type=Path)
    p.add_argument('--script',type=Path,default=Path(__file__).with_name('render_cugb_flythrough.py'))
    p.add_argument('--blender',default='blender')
    p.add_argument('--start',type=int,default=1)
    p.add_argument('--end',type=int,default=LIMIT)
    p.add_argument('--batch',type=int,default=24)
    p.add_argument('--max-batches',type=int,default=0,help='0 = run through requested range')
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--height',type=int,default=1080)
    p.add_argument('--samples',type=int,default=20)
    p.add_argument('--threads',type=int,default=7)
    p.add_argument('--engine',choices=('cycles','eevee'),default='cycles')
    p.add_argument('--native-denoise',action='store_true')
    p.add_argument('--accept-new-baseline',action='store_true')
    p.add_argument('--baseline-sha256',help='Pin the exact audited official .blend bytes')
    p.add_argument('--output',type=Path)
    p.add_argument('--crf',type=int,default=17)
    p.add_argument('--noise-filter',help='Optional explicit FFmpeg filter. Leave unset for raw render colors.')
    a=p.parse_args()
    if not 1<=a.start<=a.end<=LIMIT or not 1<=a.batch<=120 or a.max_batches<0:
        p.error('Invalid requested frame range or batch')
    if a.baseline_sha256 and (a.accept_new_baseline or not re.fullmatch(r'[0-9a-f]{64}',a.baseline_sha256)):
        p.error('--baseline-sha256 needs a lower-case hash and cannot be combined with --accept-new-baseline')
    if a.mode=='render' and (not a.blend or not a.blend.is_file() or not a.script.is_file()):
        p.error('render needs a readable --blend and --script')
    if a.mode=='encode' and (not a.output or a.output.suffix.lower()!='.mp4'):
        p.error('encode needs --output *.mp4')
    folder=a.work.resolve()
    if a.mode=='render':
        folder.mkdir(parents=True,exist_ok=True)
    try:
        with (folder/'.render.lock').open('a') as lock:
            fcntl.flock(lock.fileno(),fcntl.LOCK_EX|fcntl.LOCK_NB)
            print(json.dumps(action(a,folder,lock),ensure_ascii=False,indent=2),flush=True)
    except (BlockingIOError,ValueError,RuntimeError,OSError,subprocess.SubprocessError) as exc:
        sys.exit(str(exc))


if __name__=='__main__':
    main()
