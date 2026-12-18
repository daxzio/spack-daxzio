# Copyright 2013-2024 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack.package import *

from spack_repo.builtin.build_systems.makefile import MakefilePackage


class Icestorm(MakefilePackage):
    """Project IceStorm bitstream tools and chip databases for Lattice iCE40.

    Installs icepack / icebox (needed by nextpnr-ice40) and related utilities.
    iceprog is optional; openFPGALoader covers board programming.
    """

    homepage = "https://github.com/YosysHQ/icestorm"
    git = "https://github.com/YosysHQ/icestorm.git"

    maintainers("davekeeshan")

    license("ISC")

    version("main", branch="main")
    version("1.2", tag="v1.2", commit="bf53712e99edcb829fc931f4b517cfc74e9b0834")
    version("1.1", tag="v1.1", commit="f31c39cc2eadd0ab7f29f34becba1348ae9f8721")

    variant(
        "iceprog",
        default=False,
        description="Build iceprog (requires libftdi). Default off; use openFPGALoader.",
    )

    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("python@3:", type=("build", "run"))
    depends_on("pkgconfig", type="build")
    depends_on("libftdi", when="+iceprog")

    def _iceprog_arg(self):
        return "ICEPROG=1" if self.spec.satisfies("+iceprog") else "ICEPROG=0"

    def build(self, spec, prefix):
        make(self._iceprog_arg())

    def install(self, spec, prefix):
        make("install", f"DESTDIR={prefix}", "PREFIX=/", self._iceprog_arg())
