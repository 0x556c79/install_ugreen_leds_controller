import unittest

from test_real_runs import FakeHost, MODINFO


class ModuleFileTests(unittest.TestCase):
    def setUp(self):
        self.host = FakeHost()
        self.addCleanup(self.host.tmp.cleanup)
        self.source = self.host.root / "my driver.ko"
        self.source.write_bytes(b"custom module")
        self.host.stub("modinfo", MODINFO + '''
case "$2" in
    name) echo "${NAME:-led_ugreen}" ;;
    vermagic) echo "${VERMAGIC:-test} SMP mod_unload" ;;
    *) echo fixture ;;
esac''')

    def install(self, *args, **env):
        return self.host.run("--yes", "--persist-dir", str(self.host.persist), *args, **env)

    def test_import_and_boot_offline_then_change_kernel(self):
        result = self.install("--module-file", str(self.source))
        self.assertEqual(result.returncode, 0, result.stderr)
        marker = self.host.persist / ".module-source"
        self.assertRegex(marker.read_text(), r"^upstream:local:test:[a-f0-9]{64}\n$")
        cached = self.host.persist / "led-ugreen.ko"
        self.assertEqual(cached.read_bytes(), self.source.read_bytes())
        self.assertNotIn("curl ", self.host.take_calls())
        self.source.unlink()
        (self.host.tree / "etc/version").write_text("27.0.0\n")
        result = self.install(OFFLINE="1")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("curl ", self.host.take_calls())
        self.host.stub("uname", "echo other-kernel")
        result = self.install(VERMAGIC="other-kernel")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("curl ", self.host.take_calls())
        self.assertNotIn(":local:", marker.read_text())

    def test_rejects_bad_metadata_before_module_or_service_changes(self):
        for args, env in [((), {"NAME": "other"}), ((), {"VERMAGIC": "other"}),
                          (("--controller-source", "idx6011"), {})]:
            with self.subTest(args=args, env=env):
                result = self.install("--module-file", str(self.source), *args, **env)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse((self.host.persist / ".module-source").exists())
                self.assertFalse(list(self.host.persist.glob(".led-ugreen.ko.download.*")))
                calls = self.host.take_calls()
                for command in ["insmod ", "systemctl stop ", "curl ", "git clone"]:
                    self.assertNotIn(command, calls)

    def test_dry_run_and_missing_file(self):
        paths = self.host.paths()
        result = self.install("--dry-run", "--module-file", str(self.source))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(paths, self.host.paths())
        result = self.install("--module-file", str(self.source.with_suffix(".missing")))
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("readable, nonempty", result.stderr)

    def test_cache_digest_and_profile_must_match(self):
        for change in ["content", "profile"]:
            with self.subTest(change=change):
                result = self.install("--module-file", str(self.source))
                self.assertEqual(result.returncode, 0, result.stderr)
                if change == "content":
                    (self.host.persist / "led-ugreen.ko").write_bytes(b"modified")
                else:
                    marker = self.host.persist / ".module-source"
                    marker.write_text(marker.read_text().replace("upstream:", "idx6011:"))
                self.host.take_calls()
                result = self.install()
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("curl ", self.host.take_calls())

    def test_failed_load_restores_previous_import(self):
        result = self.install("--module-file", str(self.source))
        self.assertEqual(result.returncode, 0, result.stderr)
        cached = self.host.persist / "led-ugreen.ko"
        marker = self.host.persist / ".module-source"
        before = (cached.read_bytes(), marker.read_text())
        self.source.write_bytes(b"replacement")
        self.host.stub("insmod", '[[ "$(cat "$1")" != replacement ]]')
        result = self.install("--module-file", str(self.source), OFFLINE="1")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(before, (cached.read_bytes(), marker.read_text()))
