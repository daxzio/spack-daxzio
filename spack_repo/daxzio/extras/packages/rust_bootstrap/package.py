# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

"""Overlay builtin rust-bootstrap for rustc versions built in rust/package.py.

Remove when upstream rust@1.100 (and matching bootstrap binaries) land in
spack-packages develop.
"""

import platform

from spack.package import *
from spack_repo.builtin.packages.rust_bootstrap.package import (
    RustBootstrap as BuiltinRustBootstrap,
)

# Full matrix checksums; same layout as builtin rust_bootstrap.rust_releases.
_DAXZIO_RUST_BOOTSTRAP_RELEASES = {
    "1.99.0": {
        "darwin": {
            "x86_64": "764a72c16eb6c1ae7979766ac9b178f581a6bfc67f253717810b523ab53d4dc8",
            "aarch64": "0306e4813a6fa7d4353de68f0bb9a8216b4ca04b1cdee409d0e301f958e55dd2",
        },
        "linux": {
            "x86_64": "891c6366d7100feda0bca4c03ce63f3c9ac827cbebbc283e7433061d42c6a376",
            "aarch64": "5a30ce742be0835d9b23fc862db5cbbbc71464e1c9b1fca22917e10e4ba32a92",
            "powerpc64le": "a9d3a9fae6d5c50b2cc9933d2266a9b574ea16d70584dda73cf9b69a160fd62e",
        },
    },
}


class RustBootstrap(BuiltinRustBootstrap):
    """Builtin bootstrap binaries plus daxzio-only releases for new rustc."""

    _os = platform.system().lower()
    _target = BuiltinRustBootstrap.rust_targets.get(
        platform.machine().lower(), platform.machine().lower()
    )

    for _release, _platforms in _DAXZIO_RUST_BOOTSTRAP_RELEASES.items():
        if _os in _platforms and _target in _platforms[_os]:
            version(_release, sha256=_platforms[_os][_target])