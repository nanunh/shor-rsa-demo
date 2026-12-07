# Sign a software release with ML-DSA

A software maker signs a release, and users check it before installing. A large quantum computer could work out an RSA or ECDSA signing key from its public key and then sign malware that every user would trust; ML-DSA has no known quantum attack of that kind. This is [Step 4 of the Playbook](../../../PLAYBOOK.md#step-4-plan-signatures-and-certificates-next).

```bash
rsa-lattice-3/code/sign-a-release/run.sh
```

## The tools

```bash
openssl genpkey -algorithm ML-DSA-65 -out maker.key        # once: the signing key
openssl pkey -in maker.key -pubout -out maker.pub          # publish this
./sign.sh   maker.key thermo-app-2.1.tar.gz                # writes thermo-app-2.1.tar.gz.sig
./verify.sh maker.pub thermo-app-2.1.tar.gz                # users run this before installing
```

[`sign.sh`](sign.sh) and [`verify.sh`](verify.sh) work with any key OpenSSL can sign with. For signatures that must stay trusted for decades, such as device firmware or a root certificate, use SLH-DSA instead (`openssl genpkey -algorithm SLH-DSA-SHA2-128s`): the same commands work, and the signatures are 7,856 bytes instead of 3,309.

## The story

```text
  Signed thermo-app-2.1.tar.gz -> thermo-app-2.1.tar.gz.sig (3309 bytes)
  VALID: thermo-app-2.1.tar.gz was signed by the holder of maker.pub and has not changed

  A. Malware added to install.sh, original signature kept:
     INVALID: do not install thermo-app-2.1.tar.gz.evil (changed after signing, or not signed by maker.pub)
  B. The attacker re-signs it with their own ML-DSA key:
     INVALID: do not install thermo-app-2.1.tar.gz.evil (changed after signing, or not signed by maker.pub)
```

Attack B is why the public key must reach users by a trusted route (your website over HTTPS, your documentation, or built into the previous version), not alongside the download it protects. Keep the private key on the build machine, ideally in a hardware security module.

**Tested on** Ubuntu 26.04 LTS (OpenSSL 3.5.5) and Debian 13 (OpenSSL 3.5.10), 7 December 2026.
