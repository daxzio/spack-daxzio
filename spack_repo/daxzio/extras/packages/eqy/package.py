# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack.package import *


class Eqy(Package):
    """Equivalence checking with Yosys (EQY).

    EQY is a front-end driver for Yosys-based equivalence flows. The combine,
    partition, and recode passes are Yosys plugins that must be built with the
    same Yosys as the one used at run time. EQY version tags track Yosys releases
    (e.g. eqy@0.71 with yosys@0.71).

    Use variant ``+sby`` to pull in matching SymbiYosys for ``[strategy sby]`` flows.
    """

    homepage = "https://github.com/YosysHQ/eqy"
    git = "https://github.com/YosysHQ/eqy.git"
    url = "https://github.com/YosysHQ/eqy/archive/refs/tags/v0.71.tar.gz"

    maintainers("davekeeshan")

    license("ISC")

    version("master", branch="master")

    version("0.71", tag="v0.71", commit="33015166c47398dff1ac72a699f4212891bb0618")
    version("0.70", tag="v0.70", commit="7a92d8441aa442dd1b5543458d6f1060a8f85dd1")
    version("0.69", tag="v0.69", commit="4a72eb94fc253062464afee4d0018359017bb846")

    variant("sby", default=False, description="install matching SymbiYosys (sby)")

    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("gmake", type="build")
    depends_on("python@3:", type="run")

    depends_on("yosys@master", type=("build", "run"), when="@master")
    depends_on("yosys@0.71", type=("build", "run"), when="@0.71")
    depends_on("yosys@0.70", type=("build", "run"), when="@0.70")
    depends_on("yosys@0.69", type=("build", "run"), when="@0.69")

    depends_on("sby@0.71", type="run", when="@0.71+sby")
    depends_on("sby@0.70", type="run", when="@0.70+sby")
    depends_on("sby@0.69", type="run", when="@0.69+sby")

    def yosys_config(self):
        return join_path(self.spec["yosys"].prefix.bin, "yosys-config")

    def build(self, spec, prefix):
        make(f"YOSYS_CONFIG={self.yosys_config()}")

    def install(self, spec, prefix):
        make(f"YOSYS_CONFIG={self.yosys_config()}", f"PREFIX={prefix}", "install")