"""Copy native Sentinel-2 RGB pixels for the CUGB east-only study area."""
import argparse
from collections import Counter
import gzip
import json
import math
from pathlib import Path
from urllib.parse import urlparse
from urllib.request import urlopen
from xml.sax.saxutils import escape

import numpy as np
from osgeo import gdal,ogr,osr

HERE=Path(__file__).resolve().parent
SCENE="S2B_50TMK_20260923_0_L2A"
COLLECTION="sentinel-2-l2a"
CATALOG="https://earth-search.aws.element84.com/v1/collections"
OUTER=HERE.parent/"conference-east"/"scope-layers.json.gz"

def epsg(code):
    s=osr.SpatialReference();s.ImportFromEPSG(code)
    s.SetAxisMappingStrategy(osr.OAMS_TRADITIONAL_GIS_ORDER)
    return s

def mask_at(grid_shape,transform,d):
    cols,rows=grid_shape
    raster=gdal.GetDriverByName("MEM").Create("",cols,rows,1,gdal.GDT_Byte)
    raster.SetGeoTransform(transform);raster.SetProjection(epsg(32650).ExportToWkt())
    v=ogr.GetDriverByName("Memory").CreateDataSource("")
    layer=v.CreateLayer("CUGB scope",srs=epsg(32650))
    p=ogr.Geometry(ogr.wkbPolygon)
    for seq in d["context"]:
        r=ogr.Geometry(ogr.wkbLinearRing)
        for x,y in seq+[seq[0]]:
            r.AddPoint_2D(x+d["utm_origin"][0],y+d["utm_origin"][1])
        p.AddGeometry(r)
    f=ogr.Feature(layer.GetLayerDefn());f.SetGeometry(p);layer.CreateFeature(f)
    if gdal.RasterizeLayer(raster,[1],layer,burn_values=[1])!=0:
        raise ValueError("Could not rasterize model boundary")
    return raster.ReadAsArray()==1

def main(a):
    d=json.load(gzip.open(a.scope,"rt"))
    if d.get("scope",{}).get("centre_id")!="w299166909":
        raise ValueError("Only the verified east-side model scope is allowed.")
    with urlopen(f"{CATALOG}/{COLLECTION}/items/{a.scene}",timeout=25) as fp:
        item=json.load(fp)
    if item["id"]!=a.scene:raise ValueError("Unexpected Sentinel-2 scene")
    gdal.SetConfigOption("GDAL_DISABLE_READDIR_ON_OPEN","EMPTY_DIR")
    gdal.SetConfigOption("GDAL_HTTP_TIMEOUT","22")
    gdal.SetConfigOption("GDAL_HTTP_MAX_RETRY","0")
    def asset(k):
        info=item["assets"][k]
        href=info["href"]; parts=urlparse(href)
        if parts.scheme!="https" or parts.query or not parts.hostname or not parts.hostname.endswith(".amazonaws.com"):
            raise ValueError("Unexpected public optical archive URL")
        raster=gdal.Open("/vsicurl/"+href)
        if raster is None:
            raise ValueError("No verified source pixels")
        if not raster.GetSpatialRef().IsSame(epsg(32650)):
            raise ValueError("The scene is not at the project's native CRS")
        return raster,info
    west,south,east,north=None,None,None,None
    origins=d["utm_origin"]
    xs,ys=zip(*[(x+origins[0],y+origins[1]) for x,y in d["context"][0]])
    native,ar=asset("red")
    gt=native.GetGeoTransform()
    if not np.allclose((gt[1],gt[2],gt[4],gt[5]),(10,0,0,-10)):
        raise ValueError("Expected a north-up native 10 m image")
    c0=math.floor((min(xs)-gt[0])/10);c1=math.ceil((max(xs)-gt[0])/10)
    r0=math.floor((gt[3]-max(ys))/10);r1=math.ceil((gt[3]-min(ys))/10)
    dims=(c1-c0,r1-r0)
    outgt=(gt[0]+c0*10,10,0,gt[3]-r0*10,0,-10)
    west,north=outgt[0],outgt[3];east=west+10*dims[0];south=north-10*dims[1]
    mask=mask_at(dims,outgt,d)
    a.out.mkdir(parents=True,exist_ok=True)
    out_tif=a.out/"cugb-east-sentinel2-native-10m.tif"
    out=gdal.GetDriverByName("GTiff").Create(str(out_tif),*dims,3,gdal.GDT_UInt16,["COMPRESS=LZW"])
    out.SetGeoTransform(outgt);out.SetProjection(epsg(32650).ExportToWkt())
    sources=[];rgb=[];valid=mask.copy()
    for j,name in enumerate(("red","green","blue"),1):
        band,meta=(native,ar) if j==1 else asset(name)
        if band.GetGeoTransform()!=gt:
            raise ValueError("The three visible bands are not aligned")
        dn=band.ReadAsArray(c0,r0,*dims)
        valid&=(dn>0)
        desc=meta.get("raster:bands",[{}])[0]
        scale=float(desc.get("scale",.0001));offset=float(desc.get("offset",0))
        rgb.append(np.clip(dn.astype(np.float32)*scale+offset,0,None))
        raw=out.GetRasterBand(j); raw.SetNoDataValue(0);raw.SetScale(scale);raw.SetOffset(offset)
        raw.SetDescription(("B04","B03","B02")[j-1])
        raw.SetColorInterpretation([gdal.GCI_RedBand,gdal.GCI_GreenBand,gdal.GCI_BlueBand][j-1])
        raw.WriteArray(np.where(mask,dn,0))
        sources.append(dict(channel=name,source=meta["href"],scale=scale,offset=offset))
    out.FlushCache();out=None
    scl,flagmeta=asset("scl")
    # Use nearest-neighbour onto the RGB grid; SCL itself is only native 20 m.
    grid=gdal.Warp("",scl,format="MEM",outputBounds=(west,south,east,north),
        xRes=10,yRes=10,resampleAlg="near",dstSRS="EPSG:32650")
    flag=grid.ReadAsArray()
    counts={str(int(k)):int(n) for k,n in Counter(flag[mask]).items()}
    clouds=np.isin(flag,[3,8,9,10,11])&mask
    if int(clouds.sum())>np.ceil(mask.sum()*.03):
        raise ValueError(f"Over 3% cloud, snow or shadow in the scoped area: {counts}")
    # Fixed 0–0.30 reflectance display stretch (not super-resolution).
    # Alpha excludes surroundings outside the agreed east-only geographic mask.
    img=gdal.GetDriverByName("MEM").Create("",*dims,4,gdal.GDT_Byte)
    for j,raw in enumerate(rgb,1):
        z=np.clip(raw/.30,0,1)
        show=np.where(z<=.0031308,12.92*z,1.055*np.power(z,1/2.4)-.055)
        channel=img.GetRasterBand(j);channel.SetColorInterpretation([gdal.GCI_RedBand,gdal.GCI_GreenBand,gdal.GCI_BlueBand][j-1])
        channel.WriteArray(np.where(valid,np.rint(255*show),0).astype(np.uint8))
    alpha=img.GetRasterBand(4);alpha.SetColorInterpretation(gdal.GCI_AlphaBand);alpha.WriteArray(np.where(valid,255,0).astype(np.uint8))
    gdal.GetDriverByName("PNG").CreateCopy(str(a.out/"cugb-east-sentinel2-overlay.png"),img)
    scene=dict(id=item["id"],acquired_utc=item["properties"]["datetime"],utm_epsg=32650,
        native_resolution_m=10,qa_scl_native_resolution_m=20,stac_item=f"{CATALOG}/{COLLECTION}/items/{a.scene}",
        bands=sources,classification_source=flagmeta["href"],scope_pixel_count=int(mask.sum()),
        cloud_snow_shadow_pixels=int(clouds.sum()),valid_rgb_scope_pixels=int(valid.sum()),qa_scl_counts=counts,
        geotransform=list(outgt),dimensions=list(dims),local_utm_origin=origins,
        display="Copper Sentinel-2 reflectance converted with fixed RGB display stretch; no spatial sharpening or super-resolution.",
        attribution=f"Contains modified Copernicus Sentinel data ({item['properties']['datetime'][:4]}).")
    scene["display"]=scene["display"].replace("Copper ","Copernicus ")
    (a.out/"scene.json").write_text(json.dumps(scene,indent=2)+"\n")
    print(json.dumps({k:scene[k] for k in ["id","acquired_utc","dimensions","scope_pixel_count","cloud_snow_shadow_pixels"]},indent=2))
if __name__=="__main__":
    gdal.UseExceptions();ogr.UseExceptions()
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scene",default=SCENE)
    p.add_argument("--scope",type=Path,default=OUTER)
    p.add_argument("--out",type=Path,default=HERE)
    main(p.parse_args())
