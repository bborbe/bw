nodes['hm.sun-k3s-worker-0'] = {
    'hostname': 'sun-k3s-worker-0.hm.benjamin-borbe.de',
    'groups': {
        'ubuntu-noble',
    },
    'metadata': {
        'netplan': {
            'enabled': True,
            'ethernets': {
                'eth0': {
                    'dhcp4': False,
                    'dhcp6': False,
                    'optional': True,
                    'match': {
                        'name': 'en*',
                    },
                    'set-name': 'eth0',
                    'addresses': ['192.168.30.11/24'],
                    'routes': [
                        {
                            'to': 'default',
                            'via': '192.168.30.1',
                        }
                    ],
                    'nameservers': {
                        'addresses': ['8.8.8.8', '8.8.4.4'],
                        'search': ['hm.benjamin-borbe.de'],
                    },
                },
            },
        },
        'kvm-guest': {
            'enabled': True,
        },
        'backup_client': {
            'enabled': True,
        },
        'k3s': {
            'enabled': True,
            'agent': True,
            'network': '192.168.30.0/24',
            # Local-path storage disk. nofail + automount so an unclean VM stop
            # cannot leave the mount down until someone types `systemctl start`:
            # on 2026-11-28 the boot fsck was TERM-killed and the mount unit was
            # never attempted, so pods sat in FailedMount for 31 minutes.
            'storage_mount': {
                'uuid': '3fc2baea-d1b4-4ff5-b987-4189924fd934',
                'path': '/var/lib/rancher/k3s/storage',
                'options': 'defaults,nofail,x-systemd.automount',
            },
            'config': {
                'kubelet-arg': [
                    'image-gc-high-threshold=80',
                    'image-gc-low-threshold=70',
                    'eviction-hard=imagefs.available<10%',
                    'max-pods=512',
                ]
            },
        },
        'iptables': {
            'enabled': True,
            'nat_interfaces': [],
            'rules': {
                'filter': set({
                    '-A INPUT -m state --state NEW -p tcp --dport 80 -j ACCEPT',
                    '-A INPUT -m state --state NEW -p tcp --dport 443 -j ACCEPT',
                    '-A INPUT -m state --state NEW -p tcp --dport 6443 -j ACCEPT',
                    '-A INPUT -m state --state NEW -p tcp --dport 30000:32767 -j ACCEPT',
                }),
            },
        },
        'users': {
            'bborbe': {
                'enabled': True,
                'groups': ['sudo'],
            },
            'install': {
                'enabled': False,
            },
        },
    },
}
