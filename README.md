# Paper Index · 0.1.0
A two-page library that you can move, verify and roll back. The fictional postcard PC-04 changes drawers. The record keeps its name. Start by opening `site/index.html` in a browser with JavaScript off. Try the revision link.

## Install from a release

Download the versioned **Paper-Index-v0.1.0.zip** file and its checksum from Releases. Keep both together. Compare the digest through a trusted channel, then extract into a fresh private directory. On Linux run the following. On macOS use `shasum -a 256 -c` in place of `sha256sum -c`.

```sh
umask 077
sha256sum -c Paper-Index-v0.1.0.zip.sha256
python3 -Im zipfile -e Paper-Index-v0.1.0.zip .
cd paper-index
sha256sum -c SHA256SUMS
```

The packaged release contains these files and a manifest. A source checkout already has this layout. Compare the release tag and manifest before running code. A checksum delivered with its own file detects a damaged transfer but cannot establish authorship.

## First result
Use an ordinary account in a private, short, writable folder on a Unix computer with a supported Python 3.11 or newer. No packages, network, server account or Tor installation are needed for this exercise. macOS was tested with Python 3.12.16 and 3.15.2. The same example passed on Debian 13 (Linux x86-64, Python 3.12.16) inside an offline container. There is no ARM qualification for this release.

```sh
python3 -IB test.py
python3 -IB library.py publish
python3 -IB library.py check
```

The last two commands return the same edition ID. For this unmodified example it is `16f080f29aa5d8e129a61d898d824f54960de02c3470779c54f1dd6753f81f68`. It is the SHA-256 digest of the three-file checksum list. Open the HTML directly or start the small reader from this directory.

```sh
python3 -IB library.py serve
```

In another terminal, enter the same directory and try the following. Stop the reader with Control-C.

```sh
curl --unix-socket socket/pages.sock http://localhost/pc-04.html
curl --unix-socket socket/pages.sock -I http://localhost/SHA256SUMS
```

Only the Unix socket handles these requests. There is no TCP listener. The reader serves the index, postcard, stylesheet and checksum list. Extra files, scripts, remote hrefs, query strings and links that break this example are refused. The checks are deliberately specific to the three trusted inputs. Keep translations, account material, unpublished drafts and visitor data outside the example.

## Move a record and undo the change

1. Save the original ID from `check`. Edit the location in `site/pc-04.html` to Drawer C and append a truthful correction to its history. Leave the filename alone.
2. Run `publish`, then `check`. Compare the second ID with the first. Reload the page. A duplicate publish reuses the same verified directory.
3. Run `python3 -IB library.py restore 16f080f29aa5d8e129a61d898d824f54960de02c3470779c54f1dd6753f81f68` for the supplied first edition. Read the page and check the ID again. A rollback leaves the editable source alone. Align it with the selected edition before the next publish.
4. Back up the release folder, CURRENT and reviewed source to owner-controlled storage. On a replacement host verify the known digest independently, copy the folder, run `check`, start the reader and compare the four responses. If CURRENT is damaged, recover it from a verified backup before starting. A running reader can return its last validated in-memory copy during a failure. The command-line check must still pass before declaring recovery.

## Optional Tor service integration

Read the [Tor Project setup guide](https://community.torproject.org/onion-services/setup/) and [service overview](https://community.torproject.org/onion-services/overview/) on the separate authorized test machine. Use a maintained Tor v3 service package from an official source. Confirm provider rules, local obligations and rights first. Keep both services unprivileged with separate users. Use a dedicated group containing only the reader and that Tor process. Give the reader an empty, real, dedicated runtime directory such as `/run/paper-index`, owned by it and that group, mode 0750. Arrange for it to be recreated on boot. The reader’s other directories stay private.

Start `python3 -IB library.py serve /run/paper-index` in the checked release directory. Verify the socket is 0660 with the correct group. Test the Unix request from the Tor account. Keep Tor’s data and identity directories private to Tor. The reader needs no access to them. Review the supplied `torrc.example` for an isolated instance. Adapt it to local paths, check the exact configuration with Tor’s `--verify-config` and the local service manager, then start the separate instance only after authorizing public delivery. Keep relay, exit, SOCKS and public server ports off. Never overwrite another installation’s configuration.

Read only the new public hostname from Tor’s hostname file. Independently visit it in Tor Browser. Compare the public checksum ledger with the saved edition ID, check links and CSS offline, check the refusal cases in test.py, test restart and roll back. Do this before sharing any address. The example configuration passed a network-disabled syntax check with temporary paths. This kit did not start a second public service. The included single-process reader is for learning on a trusted host. Review capacity, isolation, request handling and supervision before operating a public service.

## Rights and support

MIT for this kit’s code, accompanying examples and documentation only. No library identity, trademarks, films, external source material or publisher text is licensed here. No vendor affiliation. The fictional example has no third-party runtime dependency beyond the Python standard library. Read SECURITY.md before use. For reproducible issues give only the kit version, OS, Python version, failing test and a redacted error. Never include a real service directory.
