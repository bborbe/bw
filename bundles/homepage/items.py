from os import walk
from os.path import join, relpath

WEB_ROOT = '/var/www/homepage'

directories = {}
files = {}

if node.metadata.get('homepage', {}).get('enabled', False):
    # files/ holds the built site as is. To publish a new version, replace its
    # contents; purge removes files from the previous one.
    source_root = join(repo.path, 'bundles', 'homepage', 'files')
    for dirpath, _, filenames in walk(source_root):
        directory = relpath(dirpath, source_root)
        directories[WEB_ROOT if directory == '.' else join(WEB_ROOT, directory)] = {
            'owner': 'root',
            'group': 'root',
            'mode': '0755',
            'purge': True,
            'needs': ['pkg_apt:nginx'],
        }
        for filename in filenames:
            name = relpath(join(dirpath, filename), source_root)
            files[join(WEB_ROOT, name)] = {
                'source': name,
                'content_type': 'binary',
                'owner': 'root',
                'group': 'root',
                'mode': '0644',
            }
