"""Verify an external source checkout before running its code."""

import os
import shutil
import subprocess
from pathlib import Path

from .contract import CONFIG


def verify_checkout(path, method):
    git = shutil.which('git') or str(Path(os.environ.get('ProgramFiles', 'C:/Program Files')) / 'Git/cmd/git.exe')
    def git_read(*args):
        return subprocess.check_output([git, '--no-optional-locks', '-C', str(path), *args], text=True).strip()

    if (Path(git_read('rev-parse', '--show-toplevel')).resolve() != path.resolve()
            or git_read('rev-parse', 'HEAD') != CONFIG['upstream'][method]
            or git_read('status', '--porcelain', '--untracked-files=no')):
        raise ValueError(f'{method} requires its clean, pinned external checkout')
