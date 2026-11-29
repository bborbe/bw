import yaml

if node.os != 'ubuntu' and node.os != 'raspbian':
    raise Exception('{} {} is not supported by this bundle'.format(node.os, node.os_version))

files = {}
svc_systemd = {}
directories = {}

if node.metadata.get('k3s', {}).get('enabled', False):
    directories['/var/lib/rancher/k3s/storage'] = {
        'mode': '0700',
        'owner': 'root',
        'group': 'root',
    }

    # Optional storage-disk mount, e.g.
    # {'uuid': '...', 'path': '/var/lib/rancher/k3s/storage',
    #  'options': 'defaults,nofail,x-systemd.automount'}
    # Only nodes that pass it own their /etc/fstab; the other k3s nodes keep the
    # image's file untouched.
    storage_mount = node.metadata.get('k3s', {}).get('storage_mount')
    if storage_mount:
        files['/etc/fstab'] = {
            'source': 'fstab',
            'content_type': 'mako',
            'context': {'mount': storage_mount},
            'mode': '0644',
            'owner': 'root',
            'group': 'root',
            # Regenerate the mount/automount units from the new line. The
            # automount itself only takes over on the next boot (or an explicit
            # `systemctl start <path>.automount`) — daemon-reload does not swap a
            # live mount for an automount.
            'triggers': ['action:systemd-reload'],
        }

    svc_systemd['multipathd.service'] = {
        'running': False,
        'enabled': False,
    }
    svc_systemd['multipathd.socket'] = {
        'running': False,
        'enabled': False,
    }
    if node.metadata.get('k3s', {}).get('agent', False):
        svc_systemd['k3s-agent'] = {
            'running': True,
            'enabled': True,
            'needs': [
                'file:/etc/rancher/k3s/config.yaml',
            ],
        }
        files['/etc/rancher/k3s/config.yaml'] = {
            'content': yaml.dump(node.metadata.get('k3s', {}).get('config', {}), default_flow_style=False, sort_keys=True),
            'mode': '0644',
            'owner': 'root',
            'group': 'root',
            'triggers': ['svc_systemd:k3s-agent:restart'],
        }
    else:
        svc_systemd['k3s'] = {
            'running': True,
            'enabled': True,
            'needs': [
                'file:/etc/rancher/k3s/config.yaml',
            ],
        }
        files['/etc/rancher/k3s/config.yaml'] = {
            'content': yaml.dump(node.metadata.get('k3s', {}).get('config', {}), default_flow_style=False, sort_keys=True),
            'mode': '0644',
            'owner': 'root',
            'group': 'root',
            'triggers': ['svc_systemd:k3s:restart'],
        }
else:
    files['/etc/rancher/k3s/config.yaml'] = {
        'delete': True,
    }
    svc_systemd['k3s'] = {
        'running': False,
        'enabled': False,
    }
    svc_systemd['k3s-agent'] = {
        'running': False,
        'enabled': False,
    }
