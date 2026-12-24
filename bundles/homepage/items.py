directories = {}
files = {}

if node.metadata.get('homepage', {}).get('enabled', False):
    directories['/var/www/homepage'] = {
        'owner': 'root',
        'group': 'root',
        'mode': '0755',
        'purge': True,
        'needs': ['pkg_apt:nginx'],
    }
    for name in ('index.html', 'impressum.html', 'style.css'):
        files['/var/www/homepage/{}'.format(name)] = {
            'source': name,
            'owner': 'root',
            'group': 'root',
            'mode': '0644',
        }
