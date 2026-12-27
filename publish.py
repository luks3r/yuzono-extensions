"""Generate the complete two-source catalog from verified signed APKs."""
import hashlib
import json
from pathlib import Path
import shutil

repo = Path('catalog')
index = []
checksums = []
for slug, name, source_id, url, nsfw in [
    ('animelibtsunagu', 'Animelib Tsunagu', 8011165528233922864, 'https://animelib.org/ru', 1),
    ('yummyanimetsunagu', 'YummyAnime Tsunagu', 95087579213257650, 'https://ru.yummyani.me', 0),
]:
    folder = Path('bundle') / slug
    info = json.loads((folder / 'info.json').read_text())
    source, = info['sources']
    pkg = 'eu.kanade.tachiyomi.animeextension.ru.' + slug
    code = int(info['versionCode'])
    version = f'16.{code}'
    if (info['packageName'], info['name'], info['versionName'], source['id'], source['baseUrl']) != (
        pkg, name, version, source_id, url
    ):
        raise ValueError(f'Unexpected identity for {slug}')
    apk = f'aniyomi-ru.{slug}-v{version}.apk'
    for asset, path in [('signed.apk', 'apk/' + apk), ('icon.png', 'icon/' + pkg + '.png')]:
        dest = repo / path
        dest.parent.mkdir(exist_ok=True)
        shutil.copyfile(folder / asset, dest)
        checksums.append(hashlib.sha256(dest.read_bytes()).hexdigest() + '  ' + path)
    index.append(dict(name='Aniyomi: ' + name, pkg=pkg, apk=apk, lang='ru', code=code,
                      version=version, nsfw=nsfw, torrent=0,
                      sources=[dict(name=name, lang='ru', id=str(source_id), baseUrl=url)]))
target = repo / 'index.min.json'
if target.exists():
    old = {item['pkg']: item['code'] for item in json.loads(target.read_text())}
    if any(item['code'] <= old[item['pkg']] for item in index):
        raise ValueError('Refusing to overwrite an existing version')
target.write_text(json.dumps(index, separators=(',', ':')))
(repo / 'index.json').write_text(json.dumps(index, indent=2) + '\n')
(repo / 'SHA256SUMS').write_text('\n'.join(checksums) + '\n')
