if node.os != 'ubuntu' and node.os != 'raspbian':
    raise Exception('{} {} is not supported by this bundle'.format(node.os, node.os_version))

files = {}
pkg_apt = {}
svc_systemd = {}
directories = {}
symlinks = {}
actions = {}

if node.metadata.get('kvm-host', {}).get('enabled', False):
    svc_systemd['libvirtd'] = {
        'running': True,
        'enabled': True,
    }
    files['/etc/libvirt/qemu.conf'] = {
        'source': 'qemu.conf',
        'content_type': 'text',
        'mode': '0644',
        'owner': 'root',
        'group': 'root',
        'triggers': ['svc_systemd:libvirtd:restart'],
    }
    files['/etc/sysctl.d/70-bridge.conf'] = {
        'source': 'bridge.conf',
        'content_type': 'text',
        'mode': '0644',
        'owner': 'root',
        'group': 'root',
    }
    files['/etc/udev/rules.d/99-bridge.rules'] = {
        'content': 'ACTION=="add", SUBSYSTEM=="module", KERNEL=="br_netfilter", RUN+="/sbin/sysctl -p /etc/sysctl.d/70-bridge.conf"',
        'mode': "0644",
    }
    files['/etc/libvirt/qemu/networks/br0.xml'] = {
        'source': 'br0.xml',
        'content_type': 'text',
        'mode': '0600',
        'owner': 'root',
        'group': 'root',
    }
    symlinks['/etc/libvirt/qemu/networks/autostart/br0.xml'] = {
        'group': 'root',
        'owner': 'root',
        'target': '/etc/libvirt/qemu/networks/br0.xml',
    }

    # Kernel module options, written to /etc/modprobe.d/<module>.conf. Deliberately
    # no trigger: reloading kvm_amd requires every VM to be shut down first, so the
    # new options take effect on the next boot or the next manual module reload —
    # never as a side effect of an apply.
    for module, options in node.metadata.get('kvm-host', {}).get('kernel_module_options', {}).items():
        # A bare string is one option, not a sequence of characters — iterating it
        # would silently write one `options` line per character.
        if isinstance(options, str):
            options = [options]
        files[f'/etc/modprobe.d/{module}.conf'] = {
            'content': ''.join(f'options {module} {option}\n' for option in options),
            'content_type': 'text',
            'owner': 'root',
            'group': 'root',
            'mode': '0644',
        }

    # OOM protection for the VMs (see files/qemu-hook). Opt-in per node: it
    # changes how the kernel picks its global-OOM victim host-wide, so a node
    # has to ask for it rather than inherit it from `enabled`.
    if node.metadata.get('kvm-host', {}).get('oom_protect', False):
        files['/etc/libvirt/hooks/qemu'] = {
            'source': 'qemu-hook',
            'content_type': 'text',
            'mode': '0755',
            'owner': 'root',
            'group': 'root',
            # libvirt picks a new hook up on daemon start. Restarting libvirtd
            # does not stop the domains and fires the `reconnect` action, so the
            # already-running VMs get their pin without a VM restart.
            'triggers': ['svc_systemd:libvirtd:restart'],
        }

    # nwfilter support for VM network restrictions
    directories['/etc/bundlewrap/nwfilter'] = {
        'owner': 'root',
        'group': 'root',
        'mode': '0755',
    }

    for vm_name, filter_config in node.metadata.get('kvm-host', {}).get('nwfilters', {}).items():
        filter_name = f'restrict-{vm_name}'

        # Store our template in bundlewrap directory (not libvirt's)
        files[f'/etc/bundlewrap/nwfilter/{filter_name}.xml'] = {
            'source': 'nwfilter.xml',
            'content_type': 'mako',
            'mode': '0644',
            'owner': 'root',
            'group': 'root',
            'context': {
                'filter_name': filter_name,
                'rules': filter_config.get('rules', []),
            },
            'triggers': [f'action:nwfilter_reload_{filter_name}'],
        }

        # Only define if different from current
        actions[f'nwfilter_reload_{filter_name}'] = {
            'command': (
                f'UUID=$(virsh nwfilter-dumpxml {filter_name} 2>/dev/null | grep -oP "(?<=<uuid>)[^<]+") && '
                f'sed "1 a\\  <uuid>$UUID</uuid>" /etc/bundlewrap/nwfilter/{filter_name}.xml | virsh nwfilter-define /dev/stdin || '
                f'virsh nwfilter-define /etc/bundlewrap/nwfilter/{filter_name}.xml'
            ),
            'triggered': True,
        }
