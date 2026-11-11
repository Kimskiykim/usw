import os, subprocess, hashlib, struct, stat, unicodedata, sys, json
root = os.getcwd()
exclude = ('.git', '.usw', 'openspec/changes', 'usw/refinements', 'usw/flows', 'usw/reviews')
raw = subprocess.check_output(['git','ls-files','-z','--cached','--others','--exclude-standard'])
paths = set(raw.split(b'\0')) - {b''}
entries = []
seen = set()
for rawpath in paths:
    path = rawpath.decode('utf-8')
    norm = unicodedata.normalize('NFC', path)
    if norm != path or path.startswith('/') or any(x in ('','.','..') for x in path.split('/')): raise ValueError(path)
    if path in seen: raise ValueError('collision '+path)
    seen.add(path)
    if any(path == e or path.startswith(e + '/') for e in exclude): continue
    try: mode = os.lstat(path).st_mode
    except FileNotFoundError: continue
    if stat.S_ISLNK(mode): kind=b'l'; payload=os.readlink(os.fsencode(path))
    elif stat.S_ISREG(mode):
        kind=b'x' if mode & 0o111 else b'f'
        with open(path,'rb') as f: payload=f.read()
    else: raise ValueError('unsupported '+path)
    pb=path.encode('utf-8'); digest=hashlib.sha256(payload).digest()
    entries.append((pb,kind,len(payload),digest))
entries.sort(key=lambda x:x[0])
manifest=b'USW-SOURCE-V1\0'+b''.join(struct.pack('>I',len(p))+p+k+struct.pack('>Q',n)+h for p,k,n,h in entries)
if len(sys.argv)>1:
    with open(sys.argv[1],'wb') as f: f.write(manifest)
    with open(sys.argv[1]+'.tsv','w') as f:
        f.write('path\tkind\tbytes\tsha256\n')
        for p,k,n,h in entries: f.write(f'{p.decode()}\t{k.decode()}\t{n}\t{h.hex()}\n')
print('usw-source-v1:'+hashlib.sha256(manifest).hexdigest(), len(entries))
