# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.cmake import CMakePackage

from spack.package import *


class Nextpnr(CMakePackage):
    """Portable FPGA place-and-route (YosysHQ nextpnr).

    Architecture binaries are selected with variants. Dedicated packages:
    nextpnr-ice40, nextpnr-gowin (himbaechel + Gowin), nextpnr-xilinx.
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

    variant("ice40", default=True, description="Build nextpnr-ice40 (IceStorm / iCEBreaker)")
    variant(
        "himbaechel",
        default=False,
        description="Build nextpnr-himbaechel with the Gowin uarch",
    )
    variant("generic", default=False, description="Build nextpnr-generic")

    conflicts("~ice40~himbaechel~generic", msg="Select at least one nextpnr architecture")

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
    depends_on("icestorm", type=("build", "run"), when="+ice40")
    depends_on("py-apicula", type=("build", "run"), when="+himbaechel")

    def cmake_args(self):
        spec = self.spec
        arches = []
        if spec.satisfies("+ice40"):
            arches.append("ice40")
        if spec.satisfies("+himbaechel"):
            arches.append("himbaechel")
        if spec.satisfies("+generic"):
            arches.append("generic")

        args = [
            f"-DARCH={';'.join(arches)}",
            "-DBUILD_GUI=OFF",
            "-DBUILD_TESTS=OFF",
        ]
        if spec.satisfies("+ice40"):
            args.append(f"-DICESTORM_INSTALL_PREFIX={spec['icestorm'].prefix}")
        if spec.satisfies("+himbaechel"):
            args.append("-DHIMBAECHEL_UARCH=gowin")
            args.append(f"-DAPYCULA_INSTALL_PREFIX={spec['py-apicula'].prefix}")
        if not spec.satisfies("@main"):
            args.append(f"-DCURRENT_GIT_VERSION=nextpnr-{spec.version}")
        return args
