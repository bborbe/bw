import bwtv as teamvault

nodes['hz.hetzner-2'] = {
    'hostname': 'hetzner-2.benjamin-borbe.de',
    'groups': {
        'ubuntu-noble',
    },
    'metadata': {
        'netplan': {
            'enabled': True,
            'ethernets': {
                'eth0': {
                    'dhcp4': True,
                    'dhcp6': False,
                },
            },
        },
        'docker': {
            'enabled': True,
        },
        # Not in the VPN, so the default relay 172.16.90.1 is unreachable. The
        # recipient's domain is hosted on this mail server, which accepts the mail
        # without a login. The sender uses the host's own domain because the SPF
        # record of benjamin-borbe.de only allows the mail server itself. The spam
        # filter needs a real HELO name that matches the reverse DNS of the host.
        'monit': {
            'mailserver': {
                'server': 'mail.benjamin-borbe.de',
                'sender': 'monit@hetzner-2.benjamin-borbe.de',
                'hostname': 'hetzner-2.benjamin-borbe.de',
            },
        },
        'valheim': {
            'enabled': True,
            'world_name': 'Igheim',
            'server_name': 'Friends',
            'server_password': teamvault.password('eOBZ4O', site='benjamin-borbe'),
        },
        'iptables': {
            'enabled': True,
            'nat_interfaces': [],
            'rules': {
                'filter': {
                    # allow forward
                    # '-A FORWARD -j ACCEPT',
                    # '-A FORWARD -i tun0 -o tun0 -j DROP',
                },
            },
        },
        'users': {
            'bborbe': {
                'enabled': True,
            },
            # Retired assistants: an explicit False deletes the account, a missing
            # entry would only leave it unmanaged.
            'openclaw': {
                'enabled': False,
            },
            'hermes': {
                'enabled': False,
            },
            # Runs the Valheim server. docker-group membership is root-equivalent on
            # this host — accepted because hetzner-2 is a game box, not
            # infrastructure. No 'sudo': True: that key grants ALL=(ALL) NOPASSWD: ALL
            # via bundles/sudo/files/users, which would defeat the narrow drop-in.
            'valheim': {
                'enabled': True,
                'uid': 11022,
                'groups': ['docker'],
            },
        },
        'backup_client': {
            'enabled': True,
        },
    },
}

# The container runs as the valheim service account (PUID/PGID), so everything the
# server writes into the /config bind mount is owned by valheim instead of root —
# the image defaults to uid/gid 0 and would otherwise recreate root-owned saves and
# backups on every run. Derived from the user item so the uid lives in one place.
_valheim_uid = nodes['hz.hetzner-2']['metadata']['users']['valheim']['uid']
nodes['hz.hetzner-2']['metadata']['valheim'].update({
    'uid': _valheim_uid,
    'gid': _valheim_uid,
})
