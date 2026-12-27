"""Runs build.py, far.py or check.py where there is no Pillow and no Arial (a Linux laptop).
Blender's own Python: python3.13 -B legion.py build.py Stalin
Only the shop signs and shelves in the picture sheet are plain stand-ins; every shape is the same as on the computer."""
import runpy,struct,sys,zlib
from pathlib import Path
import numpy as np
import atlas

def encode(raw,n):
    a=np.frombuffer(raw,np.uint8).reshape(n,n*3)
    rows=np.concatenate([np.zeros((n,1),np.uint8),a],1).tobytes()
    chunk=lambda t,d: struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
    return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',n,n,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(rows,1))+chunk(b'IEND',b'')

def decode(data):
    at,body=8,b''
    while at<len(data):
        size,=struct.unpack_from('>I',data,at)
        kind=data[at+4:at+8]
        if kind==b'IHDR': n,_,depth,color=struct.unpack_from('>IIBB',data,at+8)
        if kind==b'IDAT': body+=data[at+8:at+8+size]
        at+=size+12
    a=np.frombuffer(zlib.decompress(body),np.uint8).reshape(n,1+n*3)
    assert (depth,color)==(8,2) and not a[:,0].any(),'only pictures written by this file'
    return a[:,1:].tobytes()

def boards():
    out=b''
    for i in range(3):
        sign=np.zeros((138,432,3),np.uint8)+np.array([[119,56,43],[37,73,70],[48,60,78]][i],np.uint8)
        sign[45:92,70:362]=[228,212,176]
        sign[45:92,70:362:36]=sign[0,0]
        rng=np.random.default_rng(i)
        shelf=np.zeros((704,536,3),np.uint8)+np.array([44,38,35],np.uint8)
        for row in range(5):
            y=560-79*row
            shelf[y:y+8,9:527]=[129,86,56]
            x=16
            while x<500:
                w,h=int(rng.integers(10,40)),int(rng.integers(22,60))
                shelf[y-h:y,x:x+w]=rng.integers(60,190,3)
                x+=w+3
        out+=sign.tobytes()+shelf.tobytes()
    return out

def helper(*args,data=None):
    return boards() if args[0]=='paint' else encode(data,int(args[1])) if args[0]=='encode' else decode(data)

atlas.helper=helper
Path('views/photo').mkdir(parents=True,exist_ok=True)
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0],run_name='__main__')
