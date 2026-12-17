# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack.package import *


class Sby(Package):
    """SymbiYosys (SBY) — formal verification front-end for Yosys.

    Python driver and job engine used by Yosys formal flows (including EQY
    ``[strategy sby]``). Version tags track Yosys releases (e.g. sby@0.71 with
    yosys@0.71). SAT/SMT engines (z3, boolector, etc.) are separate Spack
    packages if a flow needs them beyond yosys-smtbmc builtins.
    """

    homepage = "https://github.com/YosysHQ/sby"
    git = "https://github.com/YosysHQ/sby.git"
    url = "https://github.com/YosysHQ/sby/archive/refs/tags/v0.71.tar.gz"

    maintainers("davekeeshan")

    license("ISC")

    version("master", branch="master")

    version("0.71", tag="v0.71", commit="79fc9eddca5e33a28cc2f2cd19c9825efd9a7255")
    version("0.70", tag="v0.70", commit="b1a1e98cba941ec8433f8dc27f416cd7bb7f14be")
    version("0.69", tag="v0.69", commit="b1a1e98cba941ec8433f8dc27f416cd7bb7f14be")
    version("0.68", tag="v0.68", commit="b1a1e98cba941ec8433f8dc27f416cd7bb7f14be")

    depends_on("gmake", type="build")
    depends_on("python@3:", type="run")

    depends_on("yosys@master", type="run", when="@master")
    depends_on("yosys@0.71", type="run", when="@0.71")
    depends_on("yosys@0.70", type="run", when="@0.70")
    depends_on("yosys@0.69", type="run", when="@0.69")
    depends_on("yosys@0.68", type="run", when="@0.68")

    def install(self, spec, prefix):
        make(f"PREFIX={prefix}", "install")