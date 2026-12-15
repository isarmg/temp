"""Screen feature overlap between panorama stations, never within one station."""
import argparse
from itertools import combinations
import json
from pathlib import Path
import sqlite3

from PIL import Image
import pycolmap as pc

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("input",type=Path)
    p.add_argument("work",type=Path)
    p.add_argument("stations",nargs="+",type=int)
    a=p.parse_args()
    a.work.mkdir(parents=True,exist_ok=False)
    pictures=a.work/"images";pictures.mkdir()
    pairs=a.work/"pairs.txt"
    names=[]
    for sid in a.stations:
        for face in "frbl":
            name=f"{sid}-{face}.jpg"
            original=a.input/str(sid)/(face+".jpg")
            with Image.open(original) as im:
                im.resize((1280,1280),Image.Resampling.LANCZOS).save(pictures/name,quality=92)
            names.append(name)
    pairs.write_text("".join(f"{i} {j}\n" for i,j in combinations(names,2) if i.split("-")[0]!=j.split("-")[0]))
    db=a.work/"matches.db"
    reader=pc.ImageReaderOptions(camera_model="SIMPLE_PINHOLE", camera_params="640,640,640")
    feats=pc.FeatureExtractionOptions(num_threads=4,max_image_size=1280,use_gpu=False)
    feats.sift.max_num_features=3600
    pc.extract_features(db,pictures,camera_mode=pc.CameraMode.SINGLE,reader_options=reader,extraction_options=feats,device=pc.Device.cpu)
    opts=pc.FeatureMatchingOptions(num_threads=4,use_gpu=False)
    verification=pc.TwoViewGeometryOptions()
    verification.ransac.random_seed=17
    pc.match_image_pairs(db,matching_options=opts,
        pairing_options=pc.ImportedPairingOptions(match_list_path=pairs),
        verification_options=verification,device=pc.Device.cpu)
    with sqlite3.connect(db) as q:
        lookup=dict(q.execute("SELECT image_id,name FROM images"))
        geoms=q.execute("SELECT pair_id,rows,config FROM two_view_geometries WHERE rows>=25").fetchall()
    configurations={int(v):k for k,v in pc.TwoViewGeometryConfiguration.__members__.items()}
    edges=[]
    for pair,count,mode in geoms:
        i,j=divmod(pair,2147483647)
        edges.append({"views":[lookup[i],lookup[j]],"inliers":count,"geometry":configurations[mode]})
    edges.sort(key=lambda e:(-e["inliers"],e["views"]))
    registration=pc.IncrementalPipelineOptions(num_threads=4,min_model_size=3,
        ba_refine_focal_length=False,ba_refine_principal_point=False,
        ba_refine_extra_params=False,max_runtime_seconds=40,random_seed=17)
    registration.mapper.init_min_num_inliers=60
    models=pc.incremental_mapping(db,pictures,a.work/"register",options=registration)
    output={"stations":a.stations,"pycolmap":pc.__version__,
            "sparse_registration":{"min_model_images":3,"min_initial_inliers":60,
                "models":[{"registered_images":len(m.reg_image_ids()),"points":m.num_points3D()}
                          for m in models.values()]},"face_pairs_tested":len(pairs.read_text().splitlines()),
            "tested_faces_per_station":"front, right, back, left",
            "edges_min_25_inliers":edges,
            "warning":"Local sparse registration screen only; no control-point alignment or Gaussian training."}
    (a.work/"overlap.json").write_text(json.dumps(output,ensure_ascii=False,indent=2)+"\n")
    print(json.dumps(output,ensure_ascii=False,indent=2))

if __name__=="__main__":
    main()
