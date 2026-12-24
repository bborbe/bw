if node.os != 'ubuntu' and node.os != 'raspbian':
    raise Exception('{} {} is not supported by this bundle'.format(node.os, node.os_version))

actions = {}
pkg_apt = {}

if node.metadata.get('discord', {}).get('enabled', False):
    # Discord has no apt repository, only a .deb download (amd64). The package is
    # a bootstrapper and the app updates itself, so install it only if missing.
    actions['install_discord'] = {
        'command': (
            'tmp=$(mktemp -d) && trap \'rm -rf "$tmp"\' EXIT && chmod 755 "$tmp" && '
            'curl -fsSL -o "$tmp/discord.deb" "https://discord.com/api/download?platform=linux&format=deb" && '
            'DEBIAN_FRONTEND=noninteractive apt-get -o DPkg::Lock::Timeout=300 install -y "$tmp/discord.deb"'
        ),
        'unless': 'dpkg-query -W -f=\'${Status}\' discord 2>/dev/null | grep -q "^install ok installed$"',
        # after all pkg_apt items: needs curl and must not race them for the dpkg lock
        'needs': ['pkg_apt:'],
        'interactive': False,
    }
else:
    pkg_apt['discord'] = {
        'installed': False,
    }
