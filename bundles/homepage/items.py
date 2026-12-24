from os.path import join

directories = {}
files = {}

homepage = node.metadata.get('homepage', {})

if homepage.get('enabled', False):
    # Test for the key only: truth-testing the Fault would resolve the secret.
    if 'impressum' not in homepage:
        raise Exception('homepage: impressum is required when the homepage is enabled')

    directories['/var/www/homepage'] = {
        'owner': 'root',
        'group': 'root',
        'mode': '0755',
        'purge': True,
        'needs': ['pkg_apt:nginx'],
    }
    for name in ('index.html', 'style.css'):
        files['/var/www/homepage/{}'.format(name)] = {
            'source': name,
            'owner': 'root',
            'group': 'root',
            'mode': '0644',
        }
    # This repo is public, so name, postal address and email come from TeamVault.
    # base64 keeps them out of the bw diff output as well.
    with open(join(repo.path, 'bundles', 'homepage', 'files', 'impressum.html'), encoding='utf-8') as f:
        impressum = homepage['impressum'].format_into(f.read())
    files['/var/www/homepage/impressum.html'] = {
        'content': impressum.b64encode(),
        'content_type': 'base64',
        'owner': 'root',
        'group': 'root',
        'mode': '0644',
    }
