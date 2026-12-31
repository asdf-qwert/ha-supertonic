"""Fetch pinned Supertonic 3 artifacts and their license at image build time."""
import hashlib
from pathlib import Path
import time
from urllib.request import urlopen

REVISION = '3cadd1ee6394adea1bd021217a0e650ede09a323'
FILES = {
    'onnx/duration_predictor.onnx': 'C3EB91414D5FF8A7A239B7FE9E34E7E2BF8A8140D8375FFB14718B1C639325DB',
    'onnx/text_encoder.onnx': 'C7BEFD5EA8C3119769E8A6C1486C4EDC6A3BC8365C67621C881BBB774B9902FF',
    'onnx/tts.json': '42078D3AEF1CD43AB43021F3C54F47D2D75CEB4E75F627F118890128B06A0D09',
    'onnx/unicode_indexer.json': '9BF7346E43883A81F8645C81224F786D43C5B57F3641F6E7671A7D6C493CB24F',
    'onnx/vector_estimator.onnx': '883AC868EA0275EF0E991524DC64F16B3C0376EFD7C320AF6B53F5B780D7C61C',
    'onnx/vocoder.onnx': '085DE76DD8E8D5836D6CA66826601F615939218F90E519F70EE8A36ED2A4C4BA',
    'voice_styles/F1.json': 'BBDEC6EE00231C2C742AD05483DF5334CAB3B52FDA3BA38E6A07059C4563DBC2',
    'voice_styles/F2.json': '7C722C6A72707B1A77F035D67F0D1351BA187738E06F7683E8C72B1DF3477FC6',
    'voice_styles/F3.json': '12F6EF2573BAA2DEFA1128069CB59F203E3AB67C92AF77B42DF8A0E3A2F7C6AB',
    'voice_styles/F4.json': 'C2FA764C1225A76DFC3E2C73E8AA4F70D9EE48793860EB34C295FFF01C2E032B',
    'voice_styles/F5.json': '45966E73316415626CF41A7D1C6F3B4C70DBC1BA2BEE5C1978EF0CE33244FC8D',
    'voice_styles/M1.json': 'E35604687F5D23694B8E91593A93EEC0E4ECA6C0B02BB8ED69139AB2EA6B0A5B',
    'voice_styles/M2.json': 'B76CBF62BAC707C710CF0AE5ABA5E31EEA1A6339A9734BFAE33AB98499534A50',
    'voice_styles/M3.json': 'EA1AC35CCB91B0D7ECAD533A2FBD0EEC10C91513D8951E3B25FBBA99954E159B',
    'voice_styles/M4.json': 'CA8EEFAD4FCD989C9379032FF3E50738ADC547EEB5E221B82593A6D7B3BAC303',
    'voice_styles/M5.json': 'DD22B92740314321F8AE11C5E87F8DD60D060F15DD3A632B5ADF77F471F77AF2',
    'LICENSE': '0D944A9110FED9A9602D60E0423A272903E7BD21AB060490774EFC77C2275E9F',
}


def download():
    for name, expected in FILES.items():
        path = Path('model', name)
        path.parent.mkdir(parents=True, exist_ok=True)
        for attempt in range(3):
            try:
                url = f'https://huggingface.co/Supertone/supertonic-3/resolve/{REVISION}/{name}'
                with urlopen(url, timeout=120) as src, path.open('wb') as dst:
                    while data := src.read(1024 * 512):
                        dst.write(data)
                with path.open('rb') as src:
                    if hashlib.file_digest(src, 'sha256').hexdigest().upper() != expected:
                        raise ValueError(f'Checksum failed for {name}')
                break
            except (OSError, ValueError):
                if attempt == 2:
                    raise
                time.sleep(3)
        print(name, flush=True)


if __name__ == "__main__":
    download()
