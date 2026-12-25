#!/usr/bin/env python3
"""Hualien SAR: fixed pre-event footprint sampling of signed delta-dB rasters."""
import argparse
import csv
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

NS = {"k": "http://www.opengis.net/kml/2.2"}

KEYS = ("ASC_VV", "ASC_VH", "DSC_VV", "DSC_VH")
PRE_SUFFIX = re.compile(r"-20231209$")

def get_pre_polygons(path):
    with zipfile.ZipFile(path) as z:
        kmls = [n for n in z.namelist() if n.lower().endswith(".kml")]
        name = "doc.kml" if "doc.kml" in kmls else kmls[0]
        root = ET.fromstring(z.read(name))
    out = {}
    points = {}
    for elem in root.findall(".//k:Placemark", NS):
        name = elem.findtext("k:name", default="", namespaces=NS)
        bid = re.match(r"B\d{2}", name)
        poly = elem.find("k:Polygon", NS)
        if not bid or not PRE_SUFFIX.search(name):
            continue
        pt = elem.findtext("k:Point/k:coordinates", namespaces=NS)
        if pt:
            if bid.group() in points: raise ValueError(name)
            points[bid.group()] = (name,tuple(map(float,pt.strip().split(",")[:2])))
        if poly is None:
            continue
        bid = bid.group()
        if bid in out:
            raise ValueError(f"Duplicate pre-event polygon: {bid}")
        raw = poly.findtext("k:outerBoundaryIs/k:LinearRing/k:coordinates", namespaces=NS)
        if not raw:
            raise ValueError(f"No outer ring: {name}")
        coords = [tuple(map(float, c.split(",")[:2])) for c in raw.split()]
        if coords[0] != coords[-1] or len(coords) < 4:
            raise ValueError(f"Unclosed or short ring: {name}")
        if poly.find("k:innerBoundaryIs", NS) is not None:
            raise ValueError(f"Unexpected inner ring: {name}; review before sampling")
        out[bid] = (name, coords)
    for key,(name,_) in points.items():
        out.setdefault(key,(name,None))
    if not out: raise ValueError("No 20231209 geometries")
    return out,points

def options_map(entries):
    d = {}
    for item in entries:
        key, sep, value = item.partition("=")
        if not sep or key not in KEYS or key in d:
            raise ValueError(f"Expected unique KEY=path (KEY in {KEYS}): {item}")
        d[key] = Path(value).expanduser().resolve()
    return d

def discover(root, overrides):
    # Match only signed changes; never substitute an absolute-change or mask product.
    tifs = [p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in (".tif", ".tiff")]
    out = {}
    for key in KEYS:
        orbit, pol = key.split("_")
        if key in overrides:
            out[key] = overrides[key]
            continue
        orbit_pattern = r"(?:ASC(?:ENDING)?)[_ -]*0?69" if orbit == "ASC" else r"(?:DSC|DESC(?:ENDING)?)[_ -]*0?105"
        candidates = []
        for p in tifs:
            stem = p.stem.upper()
            rel = str(p.relative_to(root)).upper()
            if not re.search(orbit_pattern, rel): continue
            if not re.search(r"(?<![A-Z0-9])" + pol + r"(?![A-Z0-9])", stem): continue
            if "DELTA" not in stem or "DB" not in stem: continue
            if any(word in stem for word in ("ABS", "MASK", "COVERAGE", "THRESH", "VALID")): continue
            candidates.append(p)
        if len(candidates) != 1:
            paths = "\n".join("  " + str(p) for p in candidates) or "  (none)"
            raise ValueError(f"{key}: found {len(candidates)} signed Delta dB candidates:\n{paths}\nSpecify --raster {key}=/path/to/file.tif")
        out[key] = candidates[0]
    for key,p in out.items():
        if not p.is_file(): raise FileNotFoundError(f"{key}: {p}")
    if len(set(p.resolve() for p in out.values())) != 4:
        raise ValueError("The four raster paths must be distinct.")
    return out

def status(bid, key):
    if bid == "B01" or (bid == "B03" and key.startswith("DSC")):
        return "demolition-confounded candidate"
    return "candidate; verify acquisition-date reference"

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kmz", required=True, type=Path)
    ap.add_argument("--root", type=Path, default=Path("."))
    ap.add_argument("--out", type=Path, default=Path("Building_Reference/sampling_run_01"))
    ap.add_argument("--raster", action="append", default=[], help="Override: ASC_VV=/path/signed_Delta.tif")
    ap.add_argument("--coverage", action="append", default=[], help="Optional aligned binary valid mask: ASC_VV=/path/coverage.tif; 1=valid, 0=invalid")
    ap.add_argument("--inspect", action="store_true", help="Print selected geometry and rasters; no analysis or outputs")
    args = ap.parse_args()
    raw,points = get_pre_polygons(args.kmz)
    print("PRE-EVENT SITES:")
    for bid,(name,_) in sorted(raw.items()): print(f"  {bid}: {name}")
    rasters = discover(args.root.resolve(), options_map(args.raster))
    cover = options_map(args.coverage)
    print("SIGNED DELTA dB RASTERS:")
    for key,p in rasters.items(): print(f"  {key}: {p}")
    for key,p in cover.items():
        if not p.is_file(): raise FileNotFoundError(p)
        print(f"  {key} coverage: {p}")
    if args.inspect: return

    import numpy as np
    import rasterio
    from rasterio.mask import mask
    from rasterio.windows import Window
    from shapely.geometry import Polygon, Point, mapping
    from shapely.ops import transform
    from pyproj import Transformer
    from contextlib import ExitStack

    to_utm = Transformer.from_crs("EPSG:4326", "EPSG:32651", always_xy=True)
    to_ll = Transformer.from_crs("EPSG:32651", "EPSG:4326", always_xy=True)
    zones = {}
    geom_rows = []
    for bid,(name,coords) in sorted(raw.items()):
        x,y = points.get(bid,("",(None,None)))[1]
        poly = transform(to_utm.transform, Polygon(coords)) if coords else None
        if poly is None:
            center = transform(to_utm.transform, Point(x,y))
            definition = "KMZ point only"
        else:
            if not poly.is_valid or poly.area <= 0: raise ValueError(name)
            center = poly.centroid
            definition = "centroid"
            if not poly.covers(center):
                center = poly.representative_point()
                definition = "interior representative point"
        lon,lat = to_ll.transform(center.x, center.y)
        geom_rows.append({"Building_ID":bid,"KMZ_name":name,"Latitude":lat,"Longitude":lon,
                          "KMZ_lon":x,"KMZ_lat":y,"Area_m2":poly.area if poly is not None else "","Center_definition":definition,
                          "Footprint_date":"2023-12-09 candidate"})
        zones[bid] = {"point":center,"buffer_10m":center.buffer(10),
                      "buffer_20m":center.buffer(20),"footprint":poly}
        if poly is None: del zones[bid]["footprint"]
    result=[]
    for key,path in rasters.items():
        with ExitStack() as stack:
            src = stack.enter_context(rasterio.open(path))
            if src.crs is None: raise ValueError(f"Raster has no CRS: {path}")
            if src.count != 1: raise ValueError(f"Expected single-band signed delta raster: {path}")
            cov = stack.enter_context(rasterio.open(cover[key])) if key in cover else None
            if cov is not None and (cov.crs != src.crs or cov.transform != src.transform or
                   cov.shape != src.shape or cov.count != 1):
                raise ValueError(f"Coverage grid mismatch: {key}")
            if src.nodata is None and cov is None:
                print(f"WARNING: {key} has no declared NoData or supplied coverage. Finite zeros are retained; verify coverage.")
            project = Transformer.from_crs("EPSG:32651", src.crs, always_xy=True)
            for bid, methods in zones.items():
                for method, geom in methods.items():
                    g = transform(project.transform, geom)
                    if method == "point":
                        row,col = src.index(g.x,g.y)
                        if not (0<=row<src.height and 0<=col<src.width):
                            vals = np.array([], dtype=float)
                        else:
                            win=Window(col,row,1,1)
                            arr=src.read(1,window=win,masked=True)
                            valid=~np.ma.getmaskarray(arr)&np.isfinite(arr.data)
                            if cov is not None:
                                ca=cov.read(1,window=win,masked=True)
                                valid &= (~np.ma.getmaskarray(ca)&(ca.data==1))
                            vals=arr.data[valid].astype(float)
                    else:
                        try:
                            arr,_=mask(src,[mapping(g)],crop=True,filled=False,indexes=1,all_touched=False)
                        except ValueError as exc:
                            if "overlap" not in str(exc).lower(): raise
                            vals=np.array([],dtype=float)
                        else:
                            valid=~np.ma.getmaskarray(arr)&np.isfinite(arr.data)
                            if cov is not None:
                                ca,_=mask(cov,[mapping(g)],crop=True,filled=False,indexes=1,all_touched=False)
                                valid &= (~np.ma.getmaskarray(ca)&(ca.data==1))
                            vals=arr.data[valid].astype(float)
                    n=int(vals.size); av=np.abs(vals)
                    result.append({"Building_ID":bid,"Orbit":key.split("_")[0],"Polarization":key.split("_")[1],
                       "Method":method,"Valid_pixel_count":n,"Mean_delta_dB":float(vals.mean()) if n else "",
                       "Median_delta_dB":float(np.median(vals)) if n else "",
                       "Mean_abs_delta_dB":float(av.mean()) if n else "",
                       "Median_abs_delta_dB":float(np.median(av)) if n else "",
                       "Std_delta_dB":float(vals.std(ddof=0)) if n>1 else "",
                       "Fraction_ge_1dB":float((av>=1).mean()) if n else "",
                       "Fraction_ge_2dB":float((av>=2).mean()) if n else "",
                       "Fraction_ge_3dB":float((av>=3).mean()) if n else "",
                       "Analysis_status":status(bid,key),"Raster":path.name,
                       "Coverage":str(cover.get(key,"raster mask / finite values only"))})
    assert len(result)==sum(map(len,zones.values()))*len(KEYS)
    out=args.out
    out.mkdir(parents=True,exist_ok=True)
    files=[(out/"building_geometry.csv",geom_rows),(out/"building_sar_sampling.csv",result)]
    if any(p.exists() for p,_ in files):
        raise FileExistsError("Output CSV exists; use a new --out directory to preserve results.")
    for fn,rows in files:
        with fn.open("w",encoding="utf-8-sig",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    empty=sum(r["Valid_pixel_count"]==0 for r in result)
    low=sum(r["Valid_pixel_count"]<3 for r in result if r["Method"]!="point")
    print(f"DONE: {len(geom_rows)} buildings, {len(result)} sampling rows, {empty} rows without valid pixels.")
    print(f"Non-point zones with fewer than three valid pixels: {low}; review before interpretation.")
    for fn,_ in files: print(fn.resolve())

if __name__=="__main__":
    try: main()
    except (ValueError, OSError, ImportError) as e:
        sys.exit(f"ERROR: {e}")
