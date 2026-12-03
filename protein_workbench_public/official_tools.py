"""Explicit installation of the bundled local model workers from the source project."""
import hashlib
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from urllib.request import urlopen


INSTALL_COMMAND = 'uv run --locked --extra providers proforge-install-tools'
PROTEINMPNN_REV = '8907e6671bfbfc92303b5f79c4b5e6ce47cdef57'
PROTEINMPNN_FILES = {
    'LICENSE': '82009d25ce585631f452b2b24589bdb29c559ccfefa2f200ef312ed5b501a586',
    'protein_mpnn_utils.py': '74c8f9b7553422a7a0bbd705874844ee103c8926c2c96f154a87e0b824071e1b',
}


def environment(tool):
    return Path(sys.prefix) / 'proforge-tools' / tool


def worker_python(tool):
    executable = environment(tool) / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
    if not executable.is_file():
        raise ValueError(f'Install the {tool} worker from the project root: {INSTALL_COMMAND}')
    return str(executable)


def install_proteinmpnn(python):
    purelib = subprocess.check_output(
        [python, '-c', 'import sysconfig; print(sysconfig.get_path("purelib"))'], text=True,
    ).strip()
    package = Path(purelib) / 'proforge_proteinmpnn'
    package.mkdir(exist_ok=True)
    with TemporaryDirectory(dir=package) as staging:
        for name, digest in PROTEINMPNN_FILES.items():
            target = package / name
            if target.is_file() and hashlib.sha256(target.read_bytes()).hexdigest() == digest:
                continue
            url = f'https://raw.githubusercontent.com/dauparas/ProteinMPNN/{PROTEINMPNN_REV}/{name}'
            with urlopen(url, timeout=60) as response:
                content = response.read()
            if hashlib.sha256(content).hexdigest() != digest:
                raise ValueError(f'ProteinMPNN download differs from the pinned {name}')
            temporary = Path(staging) / name
            temporary.write_bytes(content)
            temporary.replace(target)


def main():
    child_env = os.environ.copy()
    child_env.pop('VIRTUAL_ENV', None)
    for tool in ('simplefold', 'proteinmpnn'):
        print(f'Installing {tool} worker…', flush=True)
        subprocess.run(
            ['uv', 'sync', '--locked', '--no-default-groups', '--group', tool, '--python', sys.executable],
            env={**child_env, 'UV_PROJECT_ENVIRONMENT': str(environment(tool))}, check=True,
        )
    install_proteinmpnn(worker_python('proteinmpnn'))
    print('SimpleFold and ProteinMPNN workers are ready.')
