import hashlib
import os
from pathlib import Path
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'site'
BASE = os.environ.get('PAGES_URL', 'https://sleduj-tv.github.io/plugin.video.telkuj.sk').rstrip('/')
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
    files = [(n, (ROOT / n).read_bytes()) for n in ('addon.xml','main.py','icon.png','LICENSE','README.md') if (ROOT / n).is_file()]
    files += [(p.relative_to(ROOT).as_posix(), p.read_bytes()) for p in sorted((ROOT / 'resources').rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc']
    package(addon, files)
    repo = ET.Element('addon', id=REPO, name='Telkuj.sk Repository', version='1.0.0', **{'provider-name':'sleduj-tv'})
    ext = ET.SubElement(repo,'extension',point='xbmc.addon.repository',name='Telkuj.sk Repository')
    directory = ET.SubElement(ext,'dir')
    ET.SubElement(directory,'info',compressed='false').text = BASE + '/addons.xml'
    ET.SubElement(directory,'checksum').text = BASE + '/addons.xml.md5'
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
    (OUT/'.nojekyll').touch()
    (OUT/'index.html').write_text(f'<!doctype html><meta charset="utf-8"><title>Telkuj.sk</title><h1>Telkuj.sk</h1><p><a href="{REPO}/{repo_zip.name}">Kodi repository ZIP</a></p>',encoding='utf-8')

if __name__ == '__main__': main()
