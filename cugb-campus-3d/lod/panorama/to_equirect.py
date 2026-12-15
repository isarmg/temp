"""Make one offline 2:1 viewing image from six downloaded CUGB cube faces."""
import argparse
from pathlib import Path
import subprocess
import tempfile

from PIL import Image

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("faces",type=Path,help="Folder containing f,r,b,l,u,d.jpg or .png")
    p.add_argument("output",type=Path,help="JPEG or PNG file, written only if absent")
    p.add_argument("--width",type=int,help="Output width (default: four face widths)")
    a=p.parse_args()
    if a.output.exists(): p.error("output already exists")
    candidates=[ext for ext in (".jpg",".png") if all((a.faces/(f+ext)).is_file() for f in "rludfb")]
    if len(candidates)!=1:p.error("provide a folder with exactly one complete six-face format")
    ext=candidates[0]
    with Image.open(a.faces/("f"+ext)) as img: n=img.width
    width=a.width or n*4
    if width<4 or width%2:p.error("width must be an even integer of at least 4")
    atlas=Image.new("RGB",(3*n,2*n))
    for i,f in enumerate("rludfb"):
        with Image.open(a.faces/(f+ext)) as img:
            if img.size!=(n,n):raise ValueError("cube faces must have matching square sizes")
            atlas.paste(img,(i%3*n,i//3*n))
    with tempfile.TemporaryDirectory() as td:
        tile=Path(td)/"cube.png"
        atlas.save(tile,compress_level=1)
        args=["ffmpeg","-nostdin","-n","-v","error","-i",str(tile),"-vf",
              f"v360=input=c3x2:output=e:in_forder=rludfb:w={width}:h={width//2}",
              "-frames:v","1","-threads","3"]
        if a.output.suffix.lower() in (".jpg",".jpeg"):args+=["-q:v","2"]
        subprocess.run(args+[str(a.output)],check=True)

if __name__=="__main__":
    main()
