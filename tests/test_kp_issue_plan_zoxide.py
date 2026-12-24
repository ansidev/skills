import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / 'skills/kp-issue-plan/scripts/zx-import.sh'


class ZoxideImportTests(unittest.TestCase):
    def test_imports_worktree_and_nested_directories_but_prunes_generated_trees(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            worktree = root / 'work tree'
            for directory in ('src/nested', 'node_modules/package', '.git/objects', 'dist/assets'):
                (worktree / directory).mkdir(parents=True)
            binary = root / 'zoxide'
            binary.write_text('#!/bin/sh\nprintf "%s\\n" "$2" >> "$ZOXIDE_LOG"\n')
            binary.chmod(0o755)
            log = root / 'log'
            env = dict(os.environ, PATH=f'{root}:{os.environ["PATH"]}', ZOXIDE_LOG=str(log))
            result = subprocess.run(['bash', str(SCRIPT), str(worktree)], env=env, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(set(log.read_text().splitlines()), {str(worktree.resolve()), str((worktree / 'src').resolve()), str((worktree / 'src/nested').resolve())})

    def test_reports_failure_when_zoxide_rejects_a_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            worktree = root / 'worktree'
            worktree.mkdir()
            binary = root / 'zoxide'
            binary.write_text('#!/bin/sh\nexit 1\n')
            binary.chmod(0o755)
            env = dict(os.environ, PATH=f'{root}:{os.environ["PATH"]}')
            result = subprocess.run(['bash', str(SCRIPT), str(worktree)], env=env, capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(str(worktree), result.stderr)


if __name__ == '__main__':
    unittest.main()
