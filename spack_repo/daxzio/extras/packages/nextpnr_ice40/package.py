# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.cmake import CMakePackage

from spack.package import *


class NextpnrIce40(CMakePackage):
    """Place-and-route tool for Lattice iCE40 FPGAs (YosysHQ nextpnr).

    Builds only nextpnr-ice40 for the IceStorm flow used by iCEBreaker
    (yosys + nextpnr-ice40 + icepack). Icepack comes from the icestorm
    run dependency.
    """

    homepage = "https://github.com/YosysHQ/nextpnr"
    git = "https://github.com/YosysHQ/nextpnr.git"

    maintainers("davekeeshan")

    license("ISC")

    version("main", branch="main", submodules=True)
    version(
        "0.11.1",
        commit="62e659ed6748e9f60b2a4aa25dd4fe79a9605881",
        submodules=True,
    )
    version(
        "0.11",
        commit="c73affb3dcef80576b13919437d466a1115bfb3b",
        submodules=True,
    )
    version(
        "0.10",
        commit="84856bd6696e91e11a0974141a09458fb33f42b8",
        submodules=True,
    )
    version(
        "0.9",
        commit="9715a1d56580d0652b4a90d58eb4096ba537e3ce",
        submodules=True,
    )
    version("0.8.1", commit="b0626280e99d43edf1d2e086bb1459751e81519e", submodules=True)
    version("0.8", commit="0c01cb9e4182506df6cada050afca09f0d7a001f", submodules=True)

    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("cmake@3.25:", type="build", when="@0.9:")
    depends_on("cmake@3.13:", type="build", when="@:0.8.1")
    depends_on("git", type="build")
    depends_on(
        "boost+filesystem+thread+program_options+iostreams",
        type=("build", "link"),
    )
    depends_on("eigen", type=("build", "link"))
    depends_on("python@3.9:", type=("build", "link", "run"))
    depends_on("icestorm", type=("build", "run"))

    def cmake_args(self):
        spec = self.spec
        args = [
            "-DARCH=ice40",
            "-DBUILD_GUI=OFF",
            "-DBUILD_TESTS=OFF",
            f"-DICESTORM_INSTALL_PREFIX={spec['icestorm'].prefix}",
        ]
        if not spec.satisfies("@main"):
            args.append(f"-DCURRENT_GIT_VERSION=nextpnr-{spec.version}")
        return args
