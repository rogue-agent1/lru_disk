#!/usr/bin/env python3
"""Disk-backed LRU cache."""
import sys, os, json, time, hashlib
CACHE_DIR=os.environ.get('LRU_DIR','/tmp/lru_cache')
MAX_SIZE=int(os.environ.get('LRU_MAX','100'))
def _path(key): return os.path.join(CACHE_DIR,hashlib.md5(key.encode()).hexdigest())
def get(key):
    p=_path(key)
    if os.path.exists(p):
        os.utime(p); data=json.load(open(p))
        return data['value']
    return None
def put(key,value):
    os.makedirs(CACHE_DIR,exist_ok=True)
    json.dump({'key':key,'value':value,'time':time.time()},open(_path(key),'w'))
    _evict()
def _evict():
    files=[(f,os.path.getmtime(os.path.join(CACHE_DIR,f))) for f in os.listdir(CACHE_DIR)]
    if len(files)>MAX_SIZE:
        files.sort(key=lambda x:x[1])
        for f,_ in files[:len(files)-MAX_SIZE]: os.unlink(os.path.join(CACHE_DIR,f))
def stats():
    if not os.path.exists(CACHE_DIR): return {'entries':0,'bytes':0}
    files=os.listdir(CACHE_DIR)
    return {'entries':len(files),'bytes':sum(os.path.getsize(os.path.join(CACHE_DIR,f)) for f in files)}
if len(sys.argv)<2: sys.exit("Usage: lru_disk <get|put|stats> [key] [value]")
if sys.argv[1]=='get': v=get(sys.argv[2]); print(v if v else "(miss)")
elif sys.argv[1]=='put': put(sys.argv[2],sys.argv[3]); print("ok")
elif sys.argv[1]=='stats': print(json.dumps(stats()))
