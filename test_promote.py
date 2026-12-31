import json
import unittest
from pathlib import Path
from promote import promote, validate_image

class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads(Path("deployment.json").read_text())
        self.good = "registry.example.com/team/web@sha256:" + "a"*64

    def test_promotion_is_immutable_and_preserves_original(self):
        updated = promote(self.manifest, self.good)
        self.assertEqual(updated["spec"]["template"]["spec"]["containers"][0]["image"], self.good)
        self.assertNotEqual(updated, self.manifest)
        self.assertEqual(updated["spec"]["replicas"], 2)

    def test_tag_rejected(self):
        with self.assertRaises(ValueError):
            validate_image("registry.example.com/team/web:latest")

    def test_placeholder_rejected(self):
        with self.assertRaises(ValueError):
            validate_image("example.invalid/app@sha256:" + "0"*64)

    def test_missing_container(self):
        with self.assertRaises(ValueError):
            promote(self.manifest, self.good, "missing")

    def test_tag_and_digest_rejected(self):
        with self.assertRaises(ValueError):
            validate_image("registry.example.com/web:latest@sha256:" + "a"*64)
