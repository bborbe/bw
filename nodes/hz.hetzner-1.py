import bwtv as teamvault

# No includeSubDomains: other services live on subdomains with certificates of
# their own, and one expired certificate would lock browsers out of them.
HSTS = '"max-age=86400" always'  # one day while the setup is new, then a year

nodes['hz.hetzner-1'] = {
    'hostname': 'hetzner-1.benjamin-borbe.de',
    'groups': {
        'ubuntu-noble',
    },
    'metadata': {
        'conduit-server': {
            'enabled': True,
            'server_name': 'matrix.benjamin-borbe.de',
            # The Matrix delegation for benjamin-borbe.de is served by the
            # 'homepage' vhost below: only one vhost can own that server_name.
            'well_known_base_domain': None,
        },
        'homepage': {
            'enabled': True,
            # commit of github.com/bborbe/homepage that is live
            'rev': '2127d5317fb5925824ea94b8b60b73d8aeb0dafa',
        },
        'lockbox': {
            'enabled': False,
            'version': 'v0.8.0',
            'port': 8091,
            'encryption_key': teamvault.password('VO05mL', site='benjamin-borbe'),
            'basic_auth_user': teamvault.username('7qGnWL', site='benjamin-borbe'),
            'basic_auth_pass': teamvault.password('7qGnWL', site='benjamin-borbe'),
        },
        'docker': {
            'enabled': True,
        },
        'backup_client': {
            'enabled': True,
        },
        'sysctl': {
            'options': {
                'net.ipv4.ip_forward': '1',
            },
        },
        'netplan': {
            'enabled': True,
            'ethernets': {
                'eth0': {
                    'dhcp4': True,
                    'dhcp6': False,
                },
            },
        },
        'screego': {
            'enabled': True,
            'version': '1.12.6',
            'external_ip': '159.69.203.89',
            'secret': teamvault.password('xwXMpO', site='benjamin-borbe'),
            'users_file': teamvault.password('Rwgzeq', site='benjamin-borbe'),
        },
        'ip': {
            'enabled': True,
            'version': '1.1.0',
            'port': 8000,
        },
        'poste': {
            'enabled': True,
            'version': '2.5.27-2.0.1',
            'admin_port': 8001,
            # Measured working set ~1.44 GiB (redis dataset + Haraka + rspamd); the
            # bundle default of 1000m OOM-killed redis and stalled SMTP.
            'memory': '2000m',
        },
        'bind': {
            'enabled': True,
            'version': '1.4.1-202607',
        },
        'openvpn': {
            'enabled': True,
            'clients': {
                'co2hz': {'vpn_ip': '172.16.90.28', 'lan_ip': '192.168.177.6'},
                'co2wz': {'vpn_ip': '172.16.90.24', 'lan_ip': '192.168.177.7'},
                'fire': {'vpn_ip': '172.16.90.8', 'lan_ip': '192.168.10.2'},
                'hell': {'vpn_ip': '172.16.90.33', 'lan_ip': '192.168.40.2'},
                'nuke': {'vpn_ip': '172.16.90.4', 'lan_ip': '192.168.178.5'},
                'nuke-workspace': {'vpn_ip': '172.16.90.27', 'lan_ip': '192.168.178.29'},
                'sun': {'vpn_ip': '172.16.90.12', 'lan_ip': '192.168.30.2'},
                'rasp3': {'vpn_ip': '172.16.90.20', 'lan_ip': '192.168.50.2'},
                'opnsense': {'vpn_ip': '172.16.90.10', 'lan_ip': '192.168.177.3'},
                'nuke-k3s-agent-0': {'vpn_ip': '172.16.90.18', 'lan_ip': '192.168.178.35'},
                'nuke-k3s-dev': {'vpn_ip': '172.16.90.26', 'lan_ip': '192.168.178.34'},
                'nuke-k3s-dev-0': {'vpn_ip': '172.16.90.11', 'lan_ip': '192.168.178.27'},
                'nuke-k3s-dev-master-0': {'vpn_ip': '172.16.90.5', 'lan_ip': '192.168.178.30'},
                'nuke-k3s-prod-0': {'vpn_ip': '172.16.90.21', 'lan_ip': '192.168.178.28'},
                'nuke-k3s-prod-master-0': {'vpn_ip': '172.16.90.23', 'lan_ip': '192.168.178.37'},
                'nuke-k3s-prod-worker-0': {'vpn_ip': '172.16.90.22', 'lan_ip': '192.168.178.44'},
            },
        },
        'nginx': {
            'enabled': True,
            'vhosts': {
                'homepage': {
                    'ip': '159.69.203.89',
                    'server_names': [
                        'benjamin-borbe.de',
                    ],
                    'root': '/var/www/homepage/site',
                    'settings': {
                        'server_tokens': 'off',
                        'charset': 'utf-8',
                        'error_page': '404 /404.html',
                        'gzip': 'on',
                        'gzip_vary': 'on',
                        'gzip_comp_level': '6',
                        'gzip_types': 'text/css application/javascript image/svg+xml application/xml text/plain',
                        'add_header Strict-Transport-Security': HSTS,
                        'add_header X-Content-Type-Options': '"nosniff" always',
                        'add_header Referrer-Policy': '"strict-origin-when-cross-origin" always',
                        'add_header Cross-Origin-Opener-Policy': '"same-origin" always',
                        'add_header Permissions-Policy': '"camera=(), microphone=(), geolocation=()" always',
                        # The page loads nothing from other hosts and has no
                        # inline scripts or styles, so everything else is off.
                        'add_header Content-Security-Policy': '"' + '; '.join([
                            "default-src 'none'",
                            "script-src 'self'",
                            "style-src 'self'",
                            "font-src 'self'",
                            "img-src 'self' data:",
                            # the Impressum fetches the homepage behind it
                            "connect-src 'self'",
                            "base-uri 'none'",
                            "form-action 'none'",
                            "frame-ancestors 'none'",
                        ]) + '" always',
                        # Browsers keep files but ask before reuse (ETag, 304),
                        # so a deploy is visible at once.
                        'add_header Cache-Control': '"no-cache"',
                    },
                    'ssl': {
                        'force': True,
                        'cert': '/etc/letsencrypt/live/homepage/fullchain.pem',
                        'key': '/etc/letsencrypt/live/homepage/privkey.pem',
                    },
                    'locations': {
                        '/': {
                            'try_files': '$uri $uri.html $uri/ =404',
                        },
                        # .git and the BundleWrap state file; /.well-known stays public
                        '~ /\\.(?!well-known/)': {
                            'return': '404',
                        },
                        '= /.well-known/matrix/server': {
                            'default_type': 'application/json',
                            'return': '200 \'{"m.server": "matrix.benjamin-borbe.de:443"}\'',
                        },
                        '= /.well-known/matrix/client': {
                            'default_type': 'application/json',
                            'add_header Access-Control-Allow-Origin': '*',
                            'return': '200 \'{"m.homeserver": {"base_url": "https://matrix.benjamin-borbe.de"}}\'',
                        },
                    },
                    'indexes': ['index.html'],
                },
                # force is off so HTTP goes straight to the homepage, not first to
                # https:// on the redirect host itself.
                'homepage-www': {
                    'ip': '159.69.203.89',
                    'server_names': [
                        'www.benjamin-borbe.de',
                    ],
                    'settings': {
                        'server_tokens': 'off',
                        'add_header Strict-Transport-Security': HSTS,
                    },
                    'ssl': {
                        'force': False,
                        'cert': '/etc/letsencrypt/live/homepage/fullchain.pem',
                        'key': '/etc/letsencrypt/live/homepage/privkey.pem',
                    },
                    'locations': {
                        '/': {
                            'return': '301 https://benjamin-borbe.de$request_uri',
                        },
                    },
                    'indexes': [],
                },
                # Own certificate: a problem with one of these domains must not stop
                # the homepage certificate from renewing.
                'homepage-redirects': {
                    'ip': '159.69.203.89',
                    'server_names': [
                        'benjaminborbe.de',
                        'www.benjaminborbe.de',
                        'rocketnews.de',
                        'www.rocketnews.de',
                        'rocketsource.de',
                        'www.rocketsource.de',
                    ],
                    'settings': {
                        'server_tokens': 'off',
                        'add_header Strict-Transport-Security': HSTS,
                    },
                    'ssl': {
                        'force': False,
                        'cert': '/etc/letsencrypt/live/homepage-redirects/fullchain.pem',
                        'key': '/etc/letsencrypt/live/homepage-redirects/privkey.pem',
                    },
                    'locations': {
                        '/': {
                            'return': '301 https://benjamin-borbe.de$request_uri',
                        },
                    },
                    'indexes': [],
                },
                # Brought under bw management 2026-10-02: this vhost existed only
                # as a hand-made /etc/nginx/sites-enabled/redirect.conf (created
                # 2026-09-19), and the bundle's `purge: True` on sites-enabled
                # would have deleted it on the next full apply.
                'redirect': {
                    'ip': '159.69.203.89',
                    'server_names': [
                        'redirect.benjamin-borbe.de',
                    ],
                    'ssl': {
                        'force': True,
                        'cert': '/etc/letsencrypt/live/redirect.benjamin-borbe.de/fullchain.pem',
                        'key': '/etc/letsencrypt/live/redirect.benjamin-borbe.de/privkey.pem',
                    },
                    'locations': {
                        '/': {
                            'client_max_body_size': '100M',
                            'proxy_pass': 'http://192.168.178.44',
                            'proxy_http_version': '1.1',
                            'proxy_set_header Host': '$host',
                            'proxy_set_header X-Forwarded-Host': '$host:$server_port',
                            'proxy_set_header X-Forwarded-Server': '$host',
                            'proxy_set_header X-Forwarded-For': '$proxy_add_x_forwarded_for',
                            'proxy_set_header X-Forwarded-Proto': 'https',
                            'proxy_read_timeout': '300s',
                            'proxy_connect_timeout': '60s',
                            'proxy_send_timeout': '300s',
                        },
                    },
                    'indexes': [],
                },
                'matrix': {
                    'ip': '159.69.203.89',
                    'server_names': [
                        'matrix.benjamin-borbe.de',
                    ],
                    'ssl': {
                        'force': True,
                        'cert': '/etc/letsencrypt/live/matrix.benjamin-borbe.de/fullchain.pem',
                        'key': '/etc/letsencrypt/live/matrix.benjamin-borbe.de/privkey.pem',
                    },
                    'locations': {
                        '/': {
                            'proxy_pass': 'http://127.0.0.1:8448',
                            'proxy_set_header Host': '$host',
                            'proxy_set_header X-Real-IP': '$remote_addr',
                        },
                    },
                    'indexes': [],
                },
                'ip': {
                    'ip': '159.69.203.89',
                    'server_names': [
                        'ip.benjamin-borbe.de',
                    ],
                    'ssl': {
                        'force': True,
                        'cert': '/etc/letsencrypt/live/ip.benjamin-borbe.de/fullchain.pem',
                        'key': '/etc/letsencrypt/live/ip.benjamin-borbe.de/privkey.pem',
                    },
                    'locations': {
                        '/': {
                            'proxy_pass': 'http://127.0.0.1:8000',
                            'proxy_set_header Host': '$host',
                            'proxy_set_header X-Real-IP': '$remote_addr',
                            # overwrite (not $proxy_add_x_forwarded_for): nginx is the
                            # edge here, so a client-supplied XFF must not be trusted
                            'proxy_set_header X-Forwarded-For': '$remote_addr',
                        },
                    },
                    'indexes': [],
                },
                'screego': {
                    'ip': '159.69.203.89',
                    'server_names': [
                        'screen.benjamin-borbe.de',
                    ],
                    'ssl': {
                        'force': True,
                        'cert': '/etc/letsencrypt/live/screen.benjamin-borbe.de/fullchain.pem',
                        'key': '/etc/letsencrypt/live/screen.benjamin-borbe.de/privkey.pem',
                    },
                    'locations': {
                        '/': {
                            'proxy_pass': 'http://127.0.0.1:5050',
                            'proxy_set_header Host': '$host',
                            'proxy_set_header X-Real-IP': '$remote_addr',
                            'proxy_set_header Upgrade': '$http_upgrade',
                            'proxy_set_header Connection': 'upgrade',
                        },
                    },
                    'indexes': [],
                },
                'teamvault': {
                    'ip': '159.69.203.89',
                    'server_names': [
                        'teamvault.benjamin-borbe.de',
                    ],
                    'ssl': {
                        'force': True,
                        'cert': '/etc/letsencrypt/live/teamvault.benjamin-borbe.de/fullchain.pem',
                        'key': '/etc/letsencrypt/live/teamvault.benjamin-borbe.de/privkey.pem',
                    },
                    'locations': {
                        # Proxies to the TeamVault backend on nuke-k3s-prod-worker-0
                        # (192.168.178.44), reachable from this cloud host over the
                        # OpenVPN tunnel. client_max_body_size (100M) is set at
                        # location scope (valid nginx) to allow TeamVault file uploads.
                        '/': {
                            'client_max_body_size': '100M',
                            'proxy_pass': 'http://192.168.178.44/',
                            'proxy_set_header Host': '$host',
                            'proxy_set_header X-Forwarded-Host': '$host:$server_port',
                            'proxy_set_header X-Forwarded-Server': '$host',
                            'proxy_set_header X-Forwarded-For': '$proxy_add_x_forwarded_for',
                            'proxy_set_header X-Forwarded-Proto': 'https',
                        },
                    },
                    'indexes': [],
                },
                'mail': {
                    'ip': '159.69.203.89',
                    'server_names': [
                        'mail.benjamin-borbe.de',
                    ],
                    'ssl': {
                        'force': True,
                        'cert': '/etc/letsencrypt/live/mail.benjamin-borbe.de/fullchain.pem',
                        'key': '/etc/letsencrypt/live/mail.benjamin-borbe.de/privkey.pem',
                    },
                    'locations': {
                        # poste.io mail UI (still served by world's poste container on
                        # localhost:8001 until the poste service itself is migrated).
                        '/': {
                            'client_max_body_size': '100M',
                            'proxy_pass': 'http://localhost:8001/',
                            'proxy_set_header Host': '$host',
                            'proxy_set_header X-Forwarded-Host': '$host:$server_port',
                            'proxy_set_header X-Forwarded-Server': '$host',
                            'proxy_set_header X-Forwarded-For': '$proxy_add_x_forwarded_for',
                            'proxy_set_header X-Forwarded-Proto': 'https',
                        },
                    },
                    'indexes': [],
                },
                'quant': {
                    'ip': '159.69.203.89',
                    'server_names': [
                        'quant.benjamin-borbe.de',
                    ],
                    'ssl': {
                        'force': True,
                        'cert': '/etc/letsencrypt/live/quant.benjamin-borbe.de/fullchain.pem',
                        'key': '/etc/letsencrypt/live/quant.benjamin-borbe.de/privkey.pem',
                    },
                    'locations': {
                        # Website gateway on nuke-k3s-prod-worker-0 (192.168.178.44) over the
                        # VPN — same as the teamvault vhost. The .37/.44 cluster's traefik
                        # LoadBalancer advertises only the LAN IP, reached via the iroute
                        # 192.168.178.44/32 in the worker's openvpn ccd. Migrated off the old
                        # backend_servers upstream, which dev.quant/prod.quant also left on
                        # 2026-08-22 -- all three quant vhosts now target nuke workers directly.
                        '/': {
                            'client_max_body_size': '100M',
                            'proxy_pass': 'http://192.168.178.44',
                            'proxy_http_version': '1.1',
                            'proxy_set_header Host': '$host',
                            'proxy_set_header X-Forwarded-Host': '$host:$server_port',
                            'proxy_set_header X-Forwarded-Server': '$host',
                            'proxy_set_header X-Forwarded-For': '$proxy_add_x_forwarded_for',
                            'proxy_set_header X-Forwarded-Proto': 'https',
                            'proxy_set_header Upgrade': '$http_upgrade',
                            'proxy_set_header Connection': 'upgrade',
                            'access_log': '/var/log/nginx/quant.benjamin-borbe.de-access.log combined',
                        },
                    },
                    'indexes': [],
                },
                'dev.quant': {
                    'ip': '159.69.203.89',
                    'server_names': [
                        'dev.quant.benjamin-borbe.de',
                    ],
                    'ssl': {
                        'force': True,
                        'cert': '/etc/letsencrypt/live/dev.quant.benjamin-borbe.de/fullchain.pem',
                        'key': '/etc/letsencrypt/live/dev.quant.benjamin-borbe.de/privkey.pem',
                    },
                    'locations': {
                        # Dev trading UI on nuke-k3s-dev-worker-0 (192.168.178.34) over the
                        # VPN -- same pattern as the root quant vhost. traefik's LoadBalancer
                        # advertises only that LAN IP; it is reachable via the iroute from the
                        # 'nuke-k3s-dev' openvpn client (vpn 172.16.90.26 -> lan 192.168.178.34).
                        # Do NOT point at nuke-k3s-dev-master-0: the svclb DaemonSet does not
                        # tolerate node_type=master:NoSchedule, so nothing listens there.
                        # Migrated off backend_servers 2026-08-22 -- that upstream is the OLD
                        # quant masters (172.16.90.6/.7/.9 = 192.168.178.38/.39/.40), all
                        # decommissioned, so nginx had no healthy peer and served
                        # "no available server" (503).
                        '/': {
                            'client_max_body_size': '100M',
                            'proxy_pass': 'http://192.168.178.34',
                            'proxy_http_version': '1.1',
                            'proxy_set_header Host': '$host',
                            'proxy_set_header X-Forwarded-Host': '$host:$server_port',
                            'proxy_set_header X-Forwarded-Server': '$host',
                            'proxy_set_header X-Forwarded-For': '$proxy_add_x_forwarded_for',
                            'proxy_set_header X-Forwarded-Proto': 'https',
                            'proxy_set_header Upgrade': '$http_upgrade',
                            'proxy_set_header Connection': 'upgrade',
                            'proxy_read_timeout': '300s',
                            'proxy_connect_timeout': '60s',
                            'proxy_send_timeout': '300s',
                            'proxy_buffering': 'off',
                            'proxy_cache': 'off',
                        },
                    },
                    'indexes': [],
                },
                'prod.quant': {
                    'ip': '159.69.203.89',
                    'server_names': [
                        'prod.quant.benjamin-borbe.de',
                    ],
                    'ssl': {
                        'force': True,
                        'cert': '/etc/letsencrypt/live/prod.quant.benjamin-borbe.de/fullchain.pem',
                        'key': '/etc/letsencrypt/live/prod.quant.benjamin-borbe.de/privkey.pem',
                    },
                    'locations': {
                        # Production trading UI on nuke-k3s-prod-worker-0 (192.168.178.44) over
                        # the VPN -- same target the root quant vhost already uses successfully.
                        # traefik advertises 192.168.178.44 (and vpn 172.16.90.22); reachable via
                        # the iroute from the 'nuke-k3s-prod-worker-0' openvpn client.
                        # Do NOT point at nuke-k3s-prod-master-0: the svclb DaemonSet does not
                        # tolerate node_type=master:NoSchedule, so nothing listens there.
                        # Migrated off backend_servers 2026-08-22 -- see the dev.quant note.
                        '/': {
                            'client_max_body_size': '100M',
                            'proxy_pass': 'http://192.168.178.44',
                            'proxy_http_version': '1.1',
                            'proxy_set_header Host': '$host',
                            'proxy_set_header X-Forwarded-Host': '$host:$server_port',
                            'proxy_set_header X-Forwarded-Server': '$host',
                            'proxy_set_header X-Forwarded-For': '$proxy_add_x_forwarded_for',
                            'proxy_set_header X-Forwarded-Proto': 'https',
                            'proxy_set_header Upgrade': '$http_upgrade',
                            'proxy_set_header Connection': 'upgrade',
                            'proxy_read_timeout': '300s',
                            'proxy_connect_timeout': '60s',
                            'proxy_send_timeout': '300s',
                            'proxy_buffering': 'off',
                            'proxy_cache': 'off',
                        },
                    },
                    'indexes': [],
                },
                'webdav': {
                    'ip': '159.69.203.89',
                    'server_names': [
                        'webdav.benjamin-borbe.de',
                    ],
                    'root': '/home/webdav',
                    'ssl': {
                        'force': True,
                        'cert': '/etc/letsencrypt/live/webdav.benjamin-borbe.de/fullchain.pem',
                        'key': '/etc/letsencrypt/live/webdav.benjamin-borbe.de/privkey.pem',
                    },
                    'locations': {
                        # WebDAV over /home/webdav. dav_ext_methods needs the
                        # libnginx-mod-http-dav-ext package (installed by the nginx
                        # bundle). auth_basic htpasswd is rendered from TeamVault
                        # (see htpasswd_files below).
                        '/': {
                            'client_max_body_size': '100M',
                            'autoindex': 'on',
                            'dav_methods': 'PUT DELETE MKCOL COPY MOVE',
                            'dav_ext_methods': 'PROPFIND OPTIONS',
                            'auth_basic': '"Restricted area"',
                            'auth_basic_user_file': '/etc/nginx/webdav.htpasswd',
                        },
                    },
                    'indexes': [],
                },
            },
            # Vhosts removed from the dict above but still on disk. The
            # sites-enabled directory item is purge: True, so a full apply would
            # remove them — but a full apply also converges every unrelated drift
            # on the node, so each is deleted by its own scoped item instead:
            # `bw apply hz.hetzner-1 -o file:/etc/nginx/sites-enabled/<name>.conf`.
            # Drop an entry once its file is gone.
            #   driftline.conf — leaderboard torn down 2026-10-18 (phase on hold)
            #   kickstart.conf — torn down 2026-11-05 (unused; its docroot served
            #                    credential material publicly)
            #   lockbox.conf   — lockbox test install retired 2026-11-05
            #   matrix-well-known-benjamin-borbe.de.conf — replaced by homepage.conf
            'delete_vhosts': [
                'matrix-well-known-benjamin-borbe.de.conf',
                'driftline.conf',
                'kickstart.conf',
                'lockbox.conf',
            ],
            'htpasswd_files': {
                # webdav auth_basic user file (user:hash) from TeamVault.
                '/etc/nginx/webdav.htpasswd': teamvault.password('NqAE5q', site='benjamin-borbe'),
            },
            'upstreams': {
                # nuke cluster backend (over the OpenVPN tunnel) behind the quant vhosts.
                # No explicit health-check directives — faithful to world's original
                # backend-server.conf. nginx applies its default passive checks
                # (max_fails=1, fail_timeout=10s) and default proxy_next_upstream, so a
                # dead backend is marked down and retried. Explicit active health-checks
                # would be a deliberate behavior change, out of scope for this migration.
                # Retained deliberately 2026-08-22: no vhost references it any more, but
                # bundles/nginx/items.py only MANAGES upstreams.conf when at least one
                # upstream exists -- dropping the last one unmanages the file rather than
                # deleting it, leaving a stale copy on the server. Remove in a follow-up
                # that also removes the file explicitly.
                'backend_servers': [
                    '172.16.90.6',
                    '172.16.90.7',
                    '172.16.90.9',
                ],
            },
        },
        'golang': {
            'enabled': True,
            'arch': 'amd64',
            'os': 'linux',
        },
        'iptables': {
            'enabled': True,
            'nat_interfaces': [],
            'rules': {
                'filter': {
                    # allow forward
                    # '-A FORWARD -j ACCEPT',
                    # '-A FORWARD -i tun0 -o tun0 -j DROP',
                    '-A FORWARD -i tun0 -o eth0 -j ACCEPT',
                    '-A FORWARD -i eth0 -o tun0 -m state --state RELATED,ESTABLISHED -j ACCEPT',
                    '-A INPUT -p tcp -m state --state NEW -m tcp --dport 25 -j ACCEPT',
                    '-A INPUT -p tcp -m state --state NEW -m tcp --dport 53 -j ACCEPT',
                    '-A INPUT -p udp -m state --state NEW -m udp --dport 53 -j ACCEPT',
                    '-A INPUT -p tcp -m state --state NEW -m tcp --dport 80 -j ACCEPT',
                    '-A INPUT -p tcp -m state --state NEW -m tcp --dport 143 -j ACCEPT',
                    '-A INPUT -p tcp -m state --state NEW -m tcp --dport 443 -j ACCEPT',
                    '-A INPUT -p tcp -m state --state NEW -m tcp --dport 465 -j ACCEPT',
                    '-A INPUT -p tcp -m state --state NEW -m tcp --dport 563 -j ACCEPT',
                    '-A INPUT -p tcp -m state --state NEW -m tcp --dport 587 -j ACCEPT',
                    '-A INPUT -p tcp -m state --state NEW -m tcp --dport 993 -j ACCEPT',
                    '-A INPUT -p tcp -m state --state NEW -m tcp --dport 2222 -j ACCEPT',
                    '-A INPUT -p tcp -m state --state NEW -m tcp --dport 3128 -j ACCEPT',
                    '-A INPUT -p tcp -m state --state NEW -m tcp --dport 6443 -j ACCEPT',
                    '-A INPUT -p tcp -m state --state NEW -m tcp --dport 64738 -j ACCEPT',
                },
            },
        },
        'users': {
            'bborbe': {
                'enabled': True,
            },
            # Service account matching the screego container's non-root UID (1001),
            # so bw can own the secret files by name and read back a resolvable owner.
            'screego': {
                'enabled': True,
                'uid': 1001,
                'shell': '/usr/sbin/nologin',
            },
        },
    },
}
