"""Run with python3 -I scripts/test_source_integrity.py without loading project code."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SourceIntegrity(unittest.TestCase):
    def test_web_launchers(self):
        scripts = json.loads((ROOT / "package.json").read_bytes())["scripts"]
        for name in ("dev", "build"):
            with self.subTest(script=name):
                self.assertEqual(scripts[name], f"pnpm --filter @fundable/web {name}")

    def test_known_loader_indicators(self):
        for name in ("api.js", "apps", "packages", "contracts", "scripts"):
            path = ROOT / name
            for file in ([path] if name == "api.js" else path.rglob("*")):
                if file.suffix not in {".js", ".cjs", ".mjs", ".jsx", ".ts", ".tsx",
                                       ".rs", ".toml", ".json", ".sh"}:
                    continue
                if {"node_modules", ".next", "target", ".git"} & set(file.parts):
                    continue
                if file.is_symlink() or not file.is_file():
                    continue
                data = file.read_bytes()
                with self.subTest(file=str(file.relative_to(ROOT))):
                    if any(marker in data for marker in (
                        b"function y7(R,c,e,r,t,i,s,", b'v8("",x8)(', b"node api.js"
                    )):
                        self.fail("Known loader indicator found")


if __name__ == "__main__":
    unittest.main()
