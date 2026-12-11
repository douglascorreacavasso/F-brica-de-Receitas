"""Gera instaladores reais com fonte comum, payload auditável e hash SHA-256."""
import base64,hashlib,io,tarfile,zipfile,plistlib
from pathlib import Path
R=Path(__file__).resolve().parents[1]
from PIL import Image
icon=io.BytesIO();Image.open(R/'assets/icone.png').save(icon,format='ICNS')
plist=plistlib.dumps({'CFBundleIdentifier':'br.com.douglascavasso.fabricareceitas','CFBundleName':'Fábrica de Receitas','CFBundleDisplayName':'Fábrica de Receitas','CFBundleExecutable':'FabricaReceitas','CFBundleIconFile':'Fabrica.icns','CFBundlePackageType':'APPL','CFBundleShortVersionString':'35.0.0','CFBundleVersion':'35.0.0','NSHighResolutionCapable':True})
for osname in ['Linux','macOS']:
    payload=io.BytesIO()
    with tarfile.open(fileobj=payload,mode='w:gz') as t:
        for p in sorted((R/'src').rglob('*')):
            if p.is_file() and '__pycache__' not in p.parts and p.suffix in {'.py','.json','.ico','.png','.svg','.html'}:
                t.add(p,arcname=p.relative_to(R),recursive=False)
        if osname=='macOS':
            for name,data in [('Info.plist',plist),('Fabrica.icns',icon.getvalue())]:
                f=tarfile.TarInfo(name);f.size=len(data);f.mode=0o644;t.addfile(f,io.BytesIO(data))
    b=payload.getvalue();script=(R/'packaging/installer-unix.sh').read_text().replace('__TARGET_OS__','Linux' if osname=='Linux' else 'Darwin').replace('__PAYLOAD_SHA256__',hashlib.sha256(b).hexdigest()).encode()+base64.encodebytes(b)
    if osname=='Linux':
        p=R/'FabricaReceitas-Setup-Linux.sh';p.write_bytes(script);p.chmod(0o755)
    else:
        with zipfile.ZipFile(R/'FabricaReceitas-Setup-macOS.zip','w',zipfile.ZIP_DEFLATED) as z:
            f=zipfile.ZipInfo('Instalar Fabrica de Receitas.command');f.create_system=3;f.external_attr=0o100755<<16;f.compress_type=zipfile.ZIP_DEFLATED;z.writestr(f,script)
            z.writestr('LEIA-ME.txt','Extraia o ZIP, abra Instalar Fabrica de Receitas.command. O instalador pode solicitar autorização de administrador para instalar Python/Tk oficiais. Não há assinatura Developer ID nesta edição; consulte a documentação antes de abrir. O aplicativo fica em ~/Applications.\n')
