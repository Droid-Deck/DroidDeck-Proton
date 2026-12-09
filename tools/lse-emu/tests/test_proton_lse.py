from pathlib import Path
import importlib.machinery
import importlib.util
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from proton_lse import configure_lse_preload, cpu_lacks_lse

_loader = importlib.machinery.SourceFileLoader("proton_launcher", str(ROOT / "proton"))
_spec = importlib.util.spec_from_loader(_loader.name, _loader)
proton_launcher = importlib.util.module_from_spec(_spec)
_loader.exec_module(proton_launcher)


ARMV8_0 = "Processor : 0\nFeatures : fp asimd crc32\n"
ARMV8_2 = "Processor : 0\nFeatures : fp asimd atomics crc32\n"
HETEROGENEOUS = ARMV8_2 + "\nProcessor : 1\nFeatures : fp asimd crc32\n"


class CpuFeatureTest(unittest.TestCase):
    def test_armv8_0_missing_atomics_needs_emulation(self):
        self.assertTrue(cpu_lacks_lse("aarch64", ARMV8_0))

    def test_armv8_2_with_atomics_does_not_need_emulation(self):
        self.assertFalse(cpu_lacks_lse("aarch64", ARMV8_2))

    def test_any_core_without_atomics_needs_emulation(self):
        self.assertTrue(cpu_lacks_lse("aarch64", HETEROGENEOUS))

    def test_flag_match_is_exact(self):
        self.assertTrue(cpu_lacks_lse("aarch64", "Features : fp noatomics\n"))

    def test_non_arm64_or_missing_features_fail_closed(self):
        self.assertFalse(cpu_lacks_lse("x86_64", ARMV8_0))
        self.assertFalse(cpu_lacks_lse("aarch64", "processor : 0\n"))


class PreloadConfigurationTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.library = Path(self.temp.name) / "liblse_emu.so"
        self.library.write_bytes(b"test fixture")

    def tearDown(self):
        self.temp.cleanup()

    def assert_preload_library(self, env, suffixes):
        entries = env["LD_PRELOAD"].split(":")
        self.assertEqual(entries[1:], suffixes)
        preload = Path(entries[0])
        self.assertTrue(preload.is_symlink())
        self.assertEqual(preload.resolve(), self.library.resolve())

    def test_missing_lse_prepends_library_and_sets_safe_defaults(self):
        env = {"LD_PRELOAD": "/tmp/overlay.so", "WINE_LD_PRELOAD": "wine-helper.so"}
        enabled = configure_lse_preload(env, str(self.library), "aarch64", ARMV8_0)
        self.assertTrue(enabled)
        self.assert_preload_library(env, ["/tmp/overlay.so"])
        self.assertEqual(env["LSE_EMU"], "1")
        self.assertEqual(env["LSE_EMU_PATCH"], "0")
        self.assertEqual(env["WINE_LD_PRELOAD"], "wine-helper.so")

    def test_existing_options_are_preserved_and_library_is_not_duplicated(self):
        env = {
            "LD_PRELOAD": f"/tmp/overlay.so:{self.library}",
            "LSE_EMU": "1",
            "LSE_EMU_PATCH": "1",
        }
        enabled = configure_lse_preload(env, str(self.library), "aarch64", ARMV8_0)
        self.assertTrue(enabled)
        self.assert_preload_library(env, ["/tmp/overlay.so"])
        self.assertEqual(env["LSE_EMU_PATCH"], "1")

    def test_existing_preloads_split_on_spaces_and_colons(self):
        env = {"LD_PRELOAD": "/tmp/first.so /tmp/second.so:/tmp/third.so"}
        enabled = configure_lse_preload(env, str(self.library), "aarch64", ARMV8_0)
        self.assertTrue(enabled)
        self.assert_preload_library(
            env, ["/tmp/first.so", "/tmp/second.so", "/tmp/third.so"]
        )

    def test_explicit_emulator_opt_out_leaves_environment_unchanged(self):
        env = {"LD_PRELOAD": "/tmp/overlay.so", "LSE_EMU": "0"}
        before = dict(env)
        self.assertFalse(configure_lse_preload(env, str(self.library), "aarch64", ARMV8_0))
        self.assertEqual(env, before)

    def test_lse_capable_cpu_does_not_receive_preload(self):
        env = {"LD_PRELOAD": "/tmp/overlay.so"}
        before = dict(env)
        self.assertFalse(configure_lse_preload(env, str(self.library), "aarch64", ARMV8_2))
        self.assertEqual(env, before)

    def test_missing_library_or_unrecognized_cpu_leaves_environment_unchanged(self):
        env = {"LD_PRELOAD": "/tmp/overlay.so"}
        before = dict(env)
        self.assertFalse(configure_lse_preload(env, str(self.library) + ".missing", "aarch64", ARMV8_0))
        self.assertFalse(configure_lse_preload(env, str(self.library), "aarch64", "processor : 0\n"))
        self.assertEqual(env, before)

    def test_session_init_wine_environment_reaches_wine_and_wineserver(self):
        import types

        runtime = Path(self.temp.name)
        library = runtime / "lib/wine/aarch64-unix/liblse_emu.so"
        library.parent.mkdir(parents=True)
        library.write_bytes(b"test fixture")

        settings = types.ModuleType("user_settings")
        settings.user_settings = {"LC_ALL": "user-locale", "LSE_EMU_PATCH": "1"}
        proton = types.SimpleNamespace(
            user_settings_file="user_settings.py",
            host_pe_arch="aarch64-windows",
            lib_dir=str(runtime) + "/",
            dist_dir="/fake/dist/",
            media_dir="/fake/media/",
            bin_dir="/fake/bin/",
        )
        session = proton_launcher.Session.__new__(proton_launcher.Session)
        session.env = {}
        session.log_file = None

        def configure(env, path):
            return configure_lse_preload(env, path, "aarch64", ARMV8_0)

        with mock.patch.dict(sys.modules, {"user_settings": settings}), \
             mock.patch.dict("os.environ", {"PATH": "/bin"}, clear=True), \
             mock.patch.object(proton_launcher, "g_proton", proton), \
             mock.patch.object(proton_launcher, "file_exists", return_value=True), \
             mock.patch.object(proton_launcher, "log"), \
             mock.patch.object(proton_launcher, "prepend_to_env_str"), \
             mock.patch.object(proton_launcher, "configure_lse_preload", side_effect=configure), \
             mock.patch.object(proton_launcher.subprocess, "call", return_value=0) as call:
            session.init_wine()
            self.assertEqual(session.env["LC_ALL"], "user-locale")
            self.assertEqual(session.env["LSE_EMU_PATCH"], "1")
            commands = (
                ["files/bin-arm64/wine", "wineboot"],
                ["files/bin-arm64/wineserver", "-w"],
            )
            for command in commands:
                proton_launcher.Session.run_proc(session, command)

        self.assertEqual([entry.args[0] for entry in call.call_args_list], list(commands))
        self.assertTrue(all(entry.kwargs["env"] is session.env for entry in call.call_args_list))
        preload = session.env["LD_PRELOAD"].split(":", 1)[0]
        self.assertTrue(Path(preload).is_symlink())
        self.assertEqual(Path(preload).resolve(), library.resolve())

    def test_tab_in_existing_preload_filename_is_preserved(self):
        tabbed = "/tmp/overlay\\tname.so"
        env = {"LD_PRELOAD": tabbed}
        self.assertTrue(configure_lse_preload(env, str(self.library), "aarch64", ARMV8_0))
        self.assert_preload_library(env, [tabbed])

    def test_alias_uses_safe_tmp_path_even_when_tmpdir_contains_delimiters(self):
        env = {}
        with tempfile.TemporaryDirectory(prefix="unsafe tmp:") as unsafe_tmp:
            with mock.patch.dict("os.environ", {"TMPDIR": unsafe_tmp}):
                self.assertTrue(configure_lse_preload(env, str(self.library), "aarch64", ARMV8_0))
        alias = env["LD_PRELOAD"].split(":", 1)[0]
        self.assertNotIn(" ", alias)
        self.assertNotIn(":", alias)
        self.assertTrue(Path(alias).is_symlink())

    def test_mkdtemp_failure_falls_back_to_safe_original_path(self):
        safe_library = Path(self.temp.name) / "safe-lse.so"
        safe_library.write_bytes(b"test fixture")
        env = {}
        with mock.patch("proton_lse.tempfile.mkdtemp", side_effect=OSError("no temp space")):
            self.assertTrue(configure_lse_preload(env, str(safe_library), "aarch64", ARMV8_0))
        self.assertEqual(env["LD_PRELOAD"], str(safe_library))

    def test_mkdtemp_failure_does_not_use_delimited_original_path(self):
        unsafe_dir = Path(self.temp.name) / "path with space"
        unsafe_dir.mkdir()
        unsafe_library = unsafe_dir / "liblse.so"
        unsafe_library.write_bytes(b"test fixture")
        env = {}
        with mock.patch("proton_lse.tempfile.mkdtemp", side_effect=OSError("no temp space")):
            self.assertFalse(configure_lse_preload(env, str(unsafe_library), "aarch64", ARMV8_0))
        self.assertEqual(env, {})


if __name__ == "__main__":
    unittest.main()
