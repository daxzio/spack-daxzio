# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

"""Overlay builtin rust with versions not yet on spack-packages develop.

Remove this package (and rust_bootstrap below) once upstream ships the same
release; see https://github.com/spack/spack-packages/issues and rust bumps
by alecbcs / mcmehrtens.
"""

from spack.package import *
from spack_repo.builtin.packages.rust.package import Rust as BuiltinRust


class Rust(BuiltinRust):
    """Rust toolchain: builtin releases plus daxzio-only version pins."""

    version(
        "1.100.0",
        sha256="90dab90b8084eb57c35ae2b1d0b70c8e5138ace6023b22c60a5a400f586f63b2",
    )

    depends_on("rust-bootstrap@1.99:1.100", type="build", when="@1.100")