# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.cmake import CMakePackage

from spack.package import *


GOWIN_DEVICES = (
    "GW1N-1",
    "GW1NZ-1",
    "GW1N-4",
    "GW1N-9",
    "GW1N-9C",
    "GW1NS-4",
    "GW2A-18",
    "GW2A-18C",
    "GW5A-25A",
    "GW5AT-60B",
    "GW5AST-138C",
)


class NextpnrGowin(CMakePackage):
    """Place-and-route for Gowin FPGAs (YosysHQ nextpnr-himbaechel).

    Builds nextpnr-himbaechel with the Gowin uarch. gowin_pack comes from
    the py-apicula run dependency. Used by the Tang Nano OSS flow
    (yosys + nextpnr-himbaechel + gowin_pack).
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

    variant(
        "devices",
        default="GW2A-18C",
        values=GOWIN_DEVICES + ("all",),
        multi=True,
        description="Gowin families to embed chipdbs for (GW2A-18C is Tang Nano 20K)",
    )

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
    depends_on("py-apicula@0.33:", type=("build", "run"))

    def _pythonpath_apicula(self):
        platlib = self.spec["python"].package.platlib
        return join_path(self.spec["py-apicula"].prefix, platlib)

    def cmake_args(self):
        spec = self.spec
        selected = spec.variants["devices"].value
        if isinstance(selected, str):
            selected = (selected,)
        if "all" in selected:
            devices = "all"
        else:
            devices = ";".join(selected)

        args = [
            "-DARCH=himbaechel",
            "-DHIMBAECHEL_UARCH=gowin",
            f"-DHIMBAECHEL_GOWIN_DEVICES={devices}",
            "-DBUILD_GUI=OFF",
            "-DBUILD_TESTS=OFF",
        ]
        if not spec.satisfies("@main"):
            args.append(f"-DCURRENT_GIT_VERSION=nextpnr-{spec.version}")
        return args

    def setup_build_environment(self, env):
        # gowin_arch_gen.py imports apycula; Spack CMake builds do not
        # automatically put PythonPackage deps on PYTHONPATH.
        env.prepend_path("PYTHONPATH", self._pythonpath_apicula())

    def setup_run_environment(self, env):
        env.prepend_path("PATH", self.spec["py-apicula"].prefix.bin)
        env.prepend_path("PYTHONPATH", self._pythonpath_apicula())
