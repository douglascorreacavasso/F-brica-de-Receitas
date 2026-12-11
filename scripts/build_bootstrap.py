"""Create source payload and icon COFF for Go Windows x64 installer; stdlib only."""
from pathlib import Path
import struct as s, zipfile
R=Path(__file__).resolve().parent.parent; B=R/'windows/bootstrap'
with zipfile.ZipFile(B/'payload.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted((R/'src').rglob('*')):
  if p.is_file() and p.suffix in {'.py','.html','.svg','.json','.ico','.png'} and '__pycache__' not in p.parts:z.write(p,p.relative_to(R))
 for p in [R/'README.md',R/'AUTHORS.md',R/'NOTICE.md',R/'assets/icone.ico',R/'docs/INSTALACAO.md']:
  if p.exists():z.write(p,p.relative_to(R))
# Resource directory: two resource types (icon PNG and group); relocatable data RVAs.
png=(R/'assets/icone.png').read_bytes(); group=s.pack('<HHHBBBBHHIH',0,1,1,0,0,0,0,1,32,len(png),1)
rs=bytearray(160)
def directory(off, entries):
 s.pack_into('<IIHHHH',rs,off,0,0,0,0,0,len(entries))
 for i,(name,target) in enumerate(entries):s.pack_into('<II',rs,off+16+8*i,name,target)
directory(0,[(3,0x80000020),(14,0x80000038)]);directory(32,[(1,0x80000050)]);directory(56,[(1,0x80000068)]);directory(80,[(1033,128)]);directory(104,[(1033,144)])
s.pack_into('<IIII',rs,128,160,len(png),0,0);s.pack_into('<IIII',rs,144,160+len(png),len(group),0,0);rs+=png+group
raw=60; reloc=raw+len(rs); sym=reloc+20
coff=s.pack('<HHIIIHH',0x8664,1,0,sym,1,0,0)+s.pack('<8sIIIIIIHHI',b'.rsrc\0\0\0',0,0,len(rs),raw,reloc,0,2,0,0x40000040)
coff+=rs+s.pack('<IIHIIH',128,0,3,144,0,3)+s.pack('<8sIhHBB',b'.rsrc\0\0\0',0,1,0,3,0)+s.pack('<I',4)
(B/'icon.syso').write_bytes(coff)
