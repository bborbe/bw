if node.os != 'ubuntu' and node.os != 'raspbian':
    raise Exception('{} {} is not supported by this bundle'.format(node.os, node.os_version))

actions = {}
directories = {}
files = {}
svc_systemd = {}

actions['systemd-reload'] = {
    'command': 'systemctl daemon-reload',
    'triggered': True,
}

svc_systemd['systemd-logind'] = {
    'running': True,
    'enabled': True,
}

files['/etc/systemd/logind.conf'] = {
    'source': 'logind.conf',
    'content_type': 'mako',
    'context': {
        'disablePowerButton': node.metadata.get('systemd', {}).get('disable-power-button', False),
    },
    'mode': '0644',
    'owner': 'root',
    'group': 'root',
    'triggers': [
        'svc_systemd:systemd-logind:restart',
    ],
}

files['/etc/systemd/journald.conf'] = {
    'source': 'journald.conf',
    'mode': '0644',
    'owner': 'root',
    'group': 'root',
}

# Per-slice memory caps, e.g. {'user-11000.slice': '44G'}. A drop-in bounds a
# runaway user session without touching the slice's contents; daemon-reload
# applies the new MemoryMax to the already-running slice.
for slice_name, memory_max in node.metadata.get('systemd', {}).get('slice_memory_max', {}).items():
    dropin_dir = '/etc/systemd/system/{}.d'.format(slice_name)
    directories[dropin_dir] = {
        'owner': 'root',
        'group': 'root',
        'mode': '0755',
    }
    files['{}/memory.conf'.format(dropin_dir)] = {
        'content': '[Slice]\nMemoryMax={}\n'.format(memory_max),
        'content_type': 'text',
        'mode': '0644',
        'owner': 'root',
        'group': 'root',
        'triggers': ['action:systemd-reload'],
    }
