import json
import os
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml
from wyoming.tts import SynthesizeVoice

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "supertonic"
sys.path.insert(0, str(APP))
import server
import discovery
from spoken import spoken
from download import FILES


class TestApp(unittest.TestCase):
    def setUp(self):
        self.config = yaml.safe_load((APP / "config.yaml").read_text(encoding="utf-8"))
        self.opts = self.config["options"]

    def test_metadata(self):
        c = self.config
        self.assertEqual(set(c["arch"]), {"amd64", "aarch64"})
        self.assertEqual(c["discovery"], ["wyoming"])
        self.assertEqual(c["ports"], {f"{server.PORT}/tcp": None})
        self.assertEqual(set(self.opts), set(c["schema"]))
        for key, values in [("language", server.LANGUAGES), ("voice", server.VOICES)]:
            self.assertEqual(c["schema"][key], f"list({'|'.join(values)})")
        for lang in ("cs", "en"):
            cfg = yaml.safe_load((APP / "translations" / f"{lang}.yaml").read_text(encoding="utf-8"))
            self.assertEqual(set(cfg["configuration"]), set(self.opts))
        self.assertEqual({Path(f).stem for f in FILES if f.startswith("voice_styles/")}, set(server.VOICES))
        self.assertTrue(all(len(h) == 64 for h in FILES.values()))

    def test_all_voice_ids(self):
        names = set()
        for v in server.INFO.tts[0].voices:
            names.add(v.name)
            self.assertEqual(server.resolve(SynthesizeVoice(name=v.name), self.opts),
                             (v.languages[0], v.description))
        self.assertEqual(len(names), 310)

    def test_fallback(self):
        self.assertEqual(server.resolve(None, self.opts), ("cs", "F1"))
        self.assertEqual(server.resolve(SynthesizeVoice(language="sk_SK"), self.opts), ("sk", "F1"))
        self.assertEqual(server.resolve(SynthesizeVoice(name="M2", language="en-US"), self.opts), ("en", "M2"))
        self.assertEqual(server.resolve(SynthesizeVoice(name="de-M3", language="cs"), self.opts), ("de", "M3"))
        for bad in ("XX", "en-M6", "zz-F1"):
            with self.assertRaises(ValueError):
                server.resolve(SynthesizeVoice(name=bad), self.opts)

    def test_czech(self):
        pairs = {"1 °C": "jeden stupeň", "2 °C": "dva stupně", "5℃": "pět stupňů",
                 "2,2 V": "dvě celé dvě voltu", "−0,05 °C": "mínus nula celých nula pět stupně",
                 "1 %": "jedno procento", "2 %": "dvě procenta", "1 kWh": "jedna kilowatthodina",
                 "3 mm": "tři milimetry", "4 A": "čtyři ampéry", "5 kW": "pět kilowattů",
                 "1.5 °C": "jedna celá pět stupně", "1.0 kWh": "jedna kilowatthodina",
                 "45 %": "čtyřicet pět procent", "2 kWh": "dvě kilowatthodiny"}
        for s, expected in pairs.items():
            with self.subTest(s=s):
                self.assertEqual(spoken(s), expected)
        for s in ("17:20", "31.12.2026", "192.0.2.1", "F1", "Čidlo B25"):
            self.assertEqual(spoken(s), s)

    @patch.dict(os.environ, {}, clear=True)
    def test_no_supervisor(self):
        self.assertFalse(discovery.register(10209))

    @patch.dict(os.environ, {"SUPERVISOR_TOKEN":"test", "SUPERVISOR_SOCKET":"/tmp/test.sock"})
    @patch("discovery.socket.gethostname", return_value="sample-app")
    @patch("discovery.UnixConnection")
    def test_discovery(self, conn, hostname):
        reply = conn.return_value.getresponse.return_value
        reply.status = 200
        reply.read.return_value = b'{"result":"ok"}'
        self.assertTrue(discovery.register(server.PORT))
        method, url, body, headers = conn.return_value.request.call_args.args
        self.assertEqual((method, url), ("POST", "/discovery"))
        self.assertEqual(json.loads(body), {"service":"wyoming", "config":{"uri":"tcp://sample-app:10209"}})
        self.assertEqual(headers["Authorization"], "Bearer test")
