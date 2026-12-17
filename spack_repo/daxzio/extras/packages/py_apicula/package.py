# Copyright 2013-2024 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack.package import *

from spack_repo.builtin.build_systems.python import PythonPackage


class PyApicula(PythonPackage):
    """Project Apicula bitstream tools for Gowin FPGAs.

    Installs gowin_pack / gowin_unpack used with nextpnr-himbaechel.
    Uses the documented pure-Python extras (msgpack + cattrs) instead of
    the Rust fastcrc / msgspec wheels.
    """

    homepage = "https://github.com/YosysHQ/apicula"
    pypi = "apycula/apycula-0.33.tar.gz"
    git = "https://github.com/YosysHQ/apicula.git"

    maintainers("davekeeshan")

    license("MIT")

    version("0.33", sha256="9e356f5abf2c1f65000440f1bd34835c1b9381a64d2077e9870887075e086e16")
    version(
        "0.20",
        commit="47b5d441af28f67333e19cd0d5c7038b5b239e4e",
        git="https://github.com/daxzio/apicula.git",
    )

    depends_on("python@3.9:", type=("build", "run"), when="@0.33:")
    depends_on("python@3.8:3.10", type=("build", "run"), when="@0.20")
    depends_on("py-setuptools", type="build")
    depends_on("py-numpy", type=("build", "run"), when="@0.33:")
    depends_on("py-msgpack", type=("build", "run"), when="@0.33:")
    depends_on("py-cattrs", type=("build", "run"), when="@0.33:")
