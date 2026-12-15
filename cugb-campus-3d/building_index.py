"""Stable ordering for individual buildings in the frozen source snapshot."""

def sort_key(b):
    k=b["key"]; tail=k[1:]
    return (not b["campus"],k[:1],0 if tail.isdigit() else 1,
            int(tail) if tail.isdigit() else tail,*b["location"])

def building_codes(data):
    preserved={i:b.get("archive_code") for i,b in enumerate(data["buildings"])}
    if preserved and all(preserved.values()):
        if len(set(preserved.values()))!=len(preserved):
            raise ValueError("Duplicated preserved building code")
        return preserved
    counts={True:0,False:0}; result={}
    for i in sorted(range(len(data["buildings"])),key=lambda n:sort_key(data["buildings"][n])):
        b=data["buildings"][i]; k=b["campus"]; counts[k]+=1
        result[i]=("B" if k else "X")+f"{counts[k]:03d}"
    return result
