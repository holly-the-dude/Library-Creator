"""Exercise video installation on temporary storage without mounting real disks."""
from pathlib import Path
import re
import subprocess
import tempfile
import unittest


BOOTSTRAP = Path(__file__).resolve().parents[2] / "bootstrap"


class WalkthroughVideoTests(unittest.TestCase):
    def run_copy(self, root, mounted=True, mount_status=0, copy_status=None):
        function = re.search(
            r'^copy_walkthrough_videos\(\) \{\n.*?^\}',
            BOOTSTRAP.read_text(), re.M | re.S,
        ).group().replace('/Library', '${TEST_LIBRARY_ROOT}')
        stubs = f'''
msg_error() {{ printf '%s\\n' "$1"; }}
msg_step() {{ :; }}
msg_ok() {{ :; }}
mountpoint() {{ return {0 if mounted else 1}; }}
mount() {{
    printf '%s\\n' "$@" > "$mount_log"
    return {mount_status}
}}
'''
        if copy_status is not None:
            stubs += f'cp() {{ return {copy_status}; }}\n'
        return subprocess.run(
            ['/bin/bash', '-c', stubs + function + '\ncopy_walkthrough_videos "$1"',
             'bash', str(root / 'source')],
            env={'PATH': '/usr/bin:/bin', 'mount_log': str(root / 'mount-arguments'),
                 'TEST_LIBRARY_ROOT': str(root / 'usb')},
            text=True, capture_output=True, timeout=5,
        )

    def prepare_source(self, root):
        source = root / 'source/docs/videos'
        source.mkdir(parents=True)
        (source / 'Library - Add Your Own Data.mp4').write_bytes(b'video data')
        return source

    def test_copy_to_mounted_drive_and_refresh_preserves_other_content(self):
        with tempfile.TemporaryDirectory(prefix='library videos ') as directory:
            root = Path(directory)
            source = self.prepare_source(root)
            destination = root / 'usb/library/_walkthrough_videos'
            destination.mkdir(parents=True)
            (destination / 'personal.mp4').write_bytes(b'keep this')
            for contents in (b'original video', b'updated video'):
                (source / 'Library - Add Your Own Data.mp4').write_bytes(contents)
                result = self.run_copy(root)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(
                    (destination / 'Library - Add Your Own Data.mp4').read_bytes(), contents)
                self.assertEqual((destination / 'personal.mp4').read_bytes(), b'keep this')
            self.assertFalse((root / 'mount-arguments').exists())

    def test_existing_unmounted_drive_is_mounted_by_label(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.prepare_source(root)
            result = self.run_copy(root, mounted=False)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual((root / 'mount-arguments').read_text().splitlines(),
                             ['-L', 'Library_USB', str(root / 'usb')])
            self.assertTrue((root / 'usb/library/_walkthrough_videos/Library - Add Your Own Data.mp4').is_file())

    def test_mount_failure_does_not_copy_to_unmounted_storage(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.prepare_source(root)
            result = self.run_copy(root, mounted=False, mount_status=1)
            self.assertEqual(result.returncode, 1)
            self.assertIn('Cannot mount Library_USB', result.stdout)
            self.assertFalse((root / 'usb/library').exists())

    def test_missing_source_stops_before_mount_or_copy(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            result = self.run_copy(root, mounted=False)
            self.assertEqual(result.returncode, 1)
            self.assertIn('Missing', result.stdout)
            self.assertFalse((root / 'mount-arguments').exists())
            self.assertFalse((root / 'usb').exists())

    def test_copy_failure_is_reported_to_installer(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.prepare_source(root)
            result = self.run_copy(root, copy_status=1)
            self.assertEqual(result.returncode, 1)


if __name__ == '__main__':
    unittest.main()
