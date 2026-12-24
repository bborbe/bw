WEB_ROOT = '/var/www/homepage'

directories = {}
git_deploy = {}

if node.metadata.get('homepage', {}).get('enabled', False):
    directories[WEB_ROOT] = {
        'owner': 'root',
        'group': 'root',
        'mode': '0755',
        'needs': ['pkg_apt:nginx'],
    }
    # The site is the folder site/ of the repository, served as it is. To publish
    # a new version, change the commit in the node metadata.
    git_deploy[WEB_ROOT] = {
        'repo': 'https://github.com/bborbe/homepage.git',
        'rev': node.metadata['homepage']['rev'],
    }
