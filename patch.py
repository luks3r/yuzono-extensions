"""Prepare the two standalone Tsunagu variants in a disposable Yuzono checkout."""
from pathlib import Path
import re
import sys

for slug, version in zip(('animelib', 'yummyanime'), sys.argv[1:], strict=True):
    module = Path('src/ru') / slug
    source = next(module.glob('src/**/' + ('Animelib.kt' if slug == 'animelib' else 'YummyAnime.kt')))
    text = source.read_text()
    if text.count('Uri.decode(') != 4 or 'import android.net.Uri\n' not in text:
        raise ValueError(f'Review {slug} Kodik decoder changes')
    # Uri.decode preserves literal plus signs, unlike form URLDecoder.
    text = text.replace('import android.net.Uri\n', '').replace('Uri.decode(', 'decodeComponent(')
    text += '''
private fun decodeComponent(value: String): String =
    java.net.URLDecoder.decode(value.replace("+", "%2B"), "UTF-8")
'''
    text = text.replace("import app.cash.quickjs.QuickJs\n", "").replace("QuickJs.create()", "playerContext()")
    text = re.sub(r"""\.evaluate\("t='\$(videoInfo|encodedSrc)'; \$encodeScript"\)""", r".evaluatePlayer(\1, encodeScript)", text)
    if 'QuickJs' in text or '.evaluatePlayer(' not in text:
        raise ValueError('Review player runtime')
    text += Path(__file__).with_name('player.kt').read_text()
    source.write_text(text)
    build = module / 'build.gradle.kts'
    text = build.read_text()
    text, names = re.subn(r'    name = "([^"]+)"', r'    name = "\1 Tsunagu"', text)
    text, codes = re.subn(r'    versionCode = \d+', f'    versionCode = {int(version)}', text)
    if names != 1 or codes != 1:
        raise ValueError(f'Review {slug} module metadata')
    text = text.replace('dependencies {', 'dependencies {\n    compileOnly("org.graalvm.polyglot:polyglot:24.1.2")')
    build.write_text(text)
    for file in module.glob('src/**/*.kt'):
        package = 'eu.kanade.tachiyomi.animeextension.ru.' + slug
        file.write_text(file.read_text().replace(package, package + 'tsunagu'))
    module.rename(module.with_name(slug + 'tsunagu'))
