"""Use only synthetic values on a disposable Tsunagu 0.9.0."""
import json
import time
import urllib.request


def query(document):
    req = urllib.request.Request(
        'http://127.0.0.1:16007/api/graphql',
        json.dumps({'query': document}).encode(), {'Content-Type': 'application/json'},
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        result = json.load(response)
    if result.get('errors'):
        raise RuntimeError(result['errors'])
    return next(iter(result['data'].values()))


installed = query('{installedExtensions{id packageName}}')
extension, = [e for e in installed if e['packageName'].endswith('.ru.animelibtsunagu')]


def prefs(key=None, value=None):
    args = 'extensionId:' + json.dumps(extension['id'])
    if key is None:
        document = '{sourcePreferences(' + args + ')'
    else:
        document = 'mutation{setSourcePreference(' + args + ',key:' + json.dumps(key) + ',value:' + json.dumps(value) + ')'
    fields = query(document + '{key title summary currentValue}}')
    assert 'synthetic' not in json.dumps(fields)
    result = {field['key']: field for field in fields}
    assert not result['bearer_token']['currentValue']
    return result


if __name__ == '__main__':
    initial = prefs()
    for key, title in [('bearer_token', 'Bearer Token'), ('user_id', 'User ID'), ('expires_in', 'Expires In (ms)')]:
        assert initial[key]['title'] == title
    assert 'не задан' in initial['bearer_token']['summary']
    assert 'сохранён' in prefs('bearer_token', 'Bearer synthetic.test')['bearer_token']['summary']
    assert 'Неверный' in prefs('bearer_token', 'synthetic\r\nInvalid')['bearer_token']['summary']
    assert 'сохранён' in prefs()['bearer_token']['summary']
    assert prefs('user_id', '123')['user_id']['currentValue'] == '123'
    assert 'Проверьте' in prefs('expires_in', '-1')['bearer_token']['summary']
    time.sleep(0.1)
    assert 'истёк' in prefs('expires_in', '1')['bearer_token']['summary']
    prefs('expires_in', '60000')
    assert 'сохранён' in prefs('bearer_token', 'synthetic-new')['bearer_token']['summary']
    cleared = prefs('bearer_token', '-')
    assert 'не задан' in cleared['bearer_token']['summary']
    assert not cleared['user_id']['currentValue'] and not cleared['expires_in']['currentValue']
    print('Session checks passed')
