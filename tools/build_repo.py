import hashlib
import os
import shutil
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'site'
BASE = os.environ.get('REPO_URL', 'https://raw.githubusercontent.com/sleduj-tv/plugin.video.telkuj.sk/gh-pages').rstrip('/')
REPO = 'repository.telkuj.sk'

def package(node, files):
    aid, version = node.attrib['id'], node.attrib['version']
    folder = OUT / aid
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / f'{aid}-{version}.zip'
    with ZipFile(target, 'w', ZIP_DEFLATED) as z:
        for name, data in files:
            z.writestr(f'{aid}/{name}', data)
    return target

def main():
    addon = ET.parse(ROOT / 'addon.xml').getroot()
    assert addon.attrib['id'] == 'plugin.video.telkuj.sk'
    files = [(n, (ROOT / n).read_bytes()) for n in ('addon.xml','main.py','icon.png','LICENSE','README.md','service.py') if (ROOT / n).is_file()]
    files += [(p.relative_to(ROOT).as_posix(), p.read_bytes()) for p in sorted((ROOT / 'resources').rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc']
    # Publish artwork separately for Kodi repository browsing and include it in ZIP.
    packaged = {name for name, _ in files}
    for asset in addon.findall('./extension/assets/*'):
        if not asset.text or not asset.text.strip():
            continue
        relative = Path(asset.text.strip())
        if relative.is_absolute() or '..' in relative.parts:
            raise ValueError(f'Invalid artwork path: {relative}')
        source = ROOT / relative
        if not source.is_file():
            print(f'Warning: artwork not found: {relative}')
            continue
        target = OUT / addon.attrib['id'] / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        name = relative.as_posix()
        if name not in packaged:
            files.append((name, source.read_bytes()))
            packaged.add(name)
    package(addon, files)
    repo = ET.Element('addon', id=REPO, name='Telkuj.sk Repository', version='1.0.2', **{'provider-name':'sleduj-tv'})
    ext = ET.SubElement(repo,'extension',point='xbmc.addon.repository',name='Telkuj.sk Repository')
    directory = ET.SubElement(ext,'dir')
    ET.SubElement(directory,'info',compressed='false').text = BASE + '/addons.xml'
    ET.SubElement(directory,'checksum',verify='sha256').text = BASE + '/addons.xml.sha256'
    ET.SubElement(directory,'datadir',zip='true').text = BASE + '/'
    meta = ET.SubElement(repo,'extension',point='xbmc.addon.metadata')
    ET.SubElement(meta,'summary',lang='en_GB').text = 'Telkuj.sk repository'
    ET.SubElement(meta,'description',lang='en_GB').text = 'Updates for Telkuj.sk'
    ET.SubElement(meta,'platform').text = 'all'
    def xml(node): return ET.tostring(node,encoding='utf-8',xml_declaration=True)
    repo_zip = package(repo,[('addon.xml',xml(repo))])
    index = ET.Element('addons'); index.extend([addon,repo])
    data = xml(index)
    (OUT/'addons.xml').write_bytes(data)
    (OUT/'addons.xml.md5').write_text(hashlib.md5(data).hexdigest(),encoding='ascii')
    (OUT/'addons.xml.sha256').write_text(hashlib.sha256(data).hexdigest() + '\n',encoding='ascii')
    (OUT/'.nojekyll').touch()
    # Kodi file manager needs explicit links; Pages has no directory listing.
    shutil.copyfile(repo_zip, OUT / repo_zip.name)
    (OUT / 'index.html').write_text(
        f'<!doctype html><html><head><meta charset="utf-8"><title>Index of /</title></head>'
        f'<body><h1>Index of /</h1><pre><a href="{repo_zip.name}">{repo_zip.name}</a>\n</pre></body></html>',
        encoding='utf-8')
    for folder in (OUT / REPO, OUT / addon.attrib['id']):
        links = '\n'.join(f'<a href="{p.name}">{p.name}</a>' for p in sorted(folder.glob('*.zip')))
        (folder / 'index.html').write_text(
            f'<!doctype html><html><head><meta charset="utf-8"><title>Index of /{folder.name}/</title></head>'
            f'<body><h1>Index of /{folder.name}/</h1><pre><a href="../">../</a>\n{links}\n</pre></body></html>',
            encoding='utf-8')

if __name__ == '__main__': main()
