# Post-quantum HTTPS: switch it on, and check any website

This is the change that matters most today. Anyone can record encrypted web traffic now and keep it until a large quantum computer can decrypt it ("harvest now, decrypt later"). Hybrid post-quantum key exchange stops that, and on a current server it is one line of configuration. This is [Step 3 of the Playbook](../../../PLAYBOOK.md#step-3-switch-key-exchange-to-hybrid-mode-first).

```bash
rsa-lattice-3/code/https/run.sh             # all three parts
rsa-lattice-3/code/https/run.sh --offline   # skip part 3 (public websites)
```

## 1. See it work

The script starts an OpenSSL test server on port 8443 that accepts only `X25519MLKEM768`: the hybrid of the classical X25519 exchange and ML-KEM-768 that current browsers use. It then connects twice.

```text
  A current client (offers X25519MLKEM768):  X25519MLKEM768
  An old client (offers only X25519):        REFUSED (no group in common)
```

The session key comes from both halves together, so an attacker would need to break X25519 *and* ML-KEM to read the traffic. Note what does not change: the server's certificate is an ordinary classical one. Post-quantum key exchange protects the session keys; post-quantum certificates are a separate, later step ([Playbook Step 4](../../../PLAYBOOK.md#step-4-plan-signatures-and-certificates-next)).

## 2. Switch it on in nginx

On a real server, this is the whole change ([`nginx-pq.conf`](nginx-pq.conf) has it in context):

```nginx
ssl_ecdh_curve X25519MLKEM768:X25519:prime256v1;
```

nginx offers the groups in that order: hybrid post-quantum first, then classical fallbacks so that older clients can still connect. The script runs a private nginx on port 9443 with this line and shows both cases:

```text
  curl fetches the page:  Hello over post-quantum HTTPS
  curl reports:           TLSv1.3 / TLS_AES_256_GCM_SHA384 / X25519MLKEM768 / id-ecPublicKey
  A current client:       X25519MLKEM768
  An old client:          X25519   <- still served, classical fallback
```

nginx needs to be built with OpenSSL 3.5 or later (`nginx -V 2>&1 | grep OpenSSL`). After editing a real server's configuration, check it with `sudo nginx -t` before reloading. If your site sits behind a load balancer or content delivery network, that is where the TLS connection ends, so switch it on there too.

## 3. Check any website

[`check-site.sh`](check-site.sh) offers the hybrid group first, as a browser does, and reports what the server picks:

```bash
rsa-lattice-3/code/https/check-site.sh www.google.com www.cloudflare.com github.com
```

```text
  www.google.com:443           post-quantum      (X25519MLKEM768)
  www.cloudflare.com:443       post-quantum      (X25519MLKEM768)
  github.com:443               NOT post-quantum  (X25519, classical only)
```

Results as of 7 December 2026; they change as sites upgrade. Run it on your own sites and on the services you depend on. It exits 0 if every site is post-quantum, 1 if any is not, and 2 if it could not connect, so you can use it in a monitoring job.

In a browser, the connection details in the developer tools' security information name the key exchange; look for `X25519MLKEM768`.

**Tested on** Ubuntu 26.04 LTS (OpenSSL 3.5.5, nginx built with OpenSSL 3.5.5) and Debian 13 (OpenSSL 3.5.10), 7 December 2026.
