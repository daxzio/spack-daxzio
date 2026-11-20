# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.cargo import CargoPackage

from spack.package import *


class Inkvec(CargoPackage):
    """Turn raster logos, icons and illustrations into compact SVG.

    Inkvec reads PNG, JPEG, WebP, GIF, BMP or TIFF and writes an SVG whose
    geometry follows the pixels. The installed binary is ``inkvec``, built from
    the ``inkvec-cli`` crate. The optional trained restorer (``--restore``) is
    not compiled in.
    """

    homepage = "https://github.com/logolabs/inkvec"
    url = "https://github.com/logolabs/inkvec/archive/refs/tags/v0.3.1.tar.gz"
    git = "https://github.com/logolabs/inkvec.git"

    maintainers("davekeeshan")

    license("Apache-2.0")

    version("main", branch="main")
    version("0.3.1", sha256="226c8be264d76c3ab5486f253a4845832536c758c10a25f1b14ec323d4c94785")

    depends_on("rust@1.89:", type="build")
    depends_on("c", type="build")

    # Virtual workspace: the binary lives in a member crate.
    build_directory = "crates/inkvec-cli"
    build_args = ["--locked"]
