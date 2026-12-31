# Validation

## Local release checks

The Python 3.12 smoke test ran on x86-64 Windows with a cached Supertonic 3 model. It checked the SHA-256 digests of the six model assets and all ten styles, received 310 voice IDs over loopback Wyoming and requested 40 utterances. Each returned non-silent mono 16-bit audio with the advertised event framing. Coverage includes Czech with F1–F5 and M1–M5, and F1 in each of the 30 other languages. This checks audio generation and protocol compatibility. Native-speaker review of every language remains open.

The unit suite checks the app metadata, both translations, voice routing, error cases and Czech expansion. Discovery uses a simulated Supervisor. The Linux dependency resolver accepted the pinned packages for x86-64 and ARM64.

## Reproduce

Run from the root with Python 3.12 in a clean virtual environment.

```sh
python -m pip install -r supertonic/requirements.txt pyyaml
python -m unittest discover -s tests -v
(cd supertonic && python download.py)
python tests/smoke.py supertonic/model
```

The download is only needed if the model files are missing. Review [the model terms](THIRD_PARTY.md) before downloading. The tests do not play, upload or store generated audio.

## Before release

- Run the included GitHub Actions workflow on Linux amd64 and aarch64. The workflow builds locally on each runner, disables the container network and requests synthesis on loopback. It does not publish an image.
- Install on a disposable Home Assistant OS instance. Confirm the discovery dialog appears after startup and that one integration stays configured across restarts. Confirm both Czech and English option translations.
- Choose different languages in two Assist pipelines. Verify an explicit voice survives a restart and speech still works with WAN access disabled.
- Test on a physical Raspberry Pi before reporting measured ARM performance.

The container builds, a real Supervisor discovery handshake and physical ARM hardware were not available during the initial local verification.
