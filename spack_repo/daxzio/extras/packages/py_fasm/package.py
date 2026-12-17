# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.generic import Package

from spack.package import *


class PyFasm(Package):
    """FPGA Assembly (FASM) parser and generation library.

    Provides the Python ``fasm`` module used by Project X-Ray's fasm2frames
    utility. The fast ANTLR C++ parser needs cmake, a JRE (ANTLR generator),
    util-linux-uuid, Cython, and git submodules. pip/PEP517 drops those
    flags, so this package runs ``setup.py install --antlr-runtime=static``.
    """

    homepage = "https://github.com/openXC7/fasm"
    git = "https://github.com/openXC7/fasm.git"

    maintainers("davekeeshan")

    license("Apache-2.0")

    version("master", branch="master", submodules=True)
    version(
        "2026.03.01",
        commit="2f57ccb1727a120e8cacbb95c578f3c71bdcc95a",
        submodules=True,
    )

    # Spack's git tarball cache omits submodule trees. Fetch them explicitly.
    resource(
        name="antlr4",
        git="https://github.com/antlr/antlr4.git",
        commit="c79b0fd80c9d200f2eae5af224913a5617801185",
        destination="third_party",
        placement="antlr4",
    )
    resource(
        name="googletest",
        git="https://github.com/google/googletest.git",
        commit="703bd9caab50b139428cea1aaff9974ebee5742e",
        destination="third_party",
        placement="googletest",
    )

    extends("python")

    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("cmake@3.7:", type="build")
    depends_on("openjdk@21.0.3_9", type="build")
    depends_on("util-linux-uuid", type=("build", "link"))
    depends_on("python@3.8:", type=("build", "run"))
    depends_on("py-setuptools", type="build")
    depends_on("py-cython", type="build")
    depends_on("py-textx", type=("build", "run"))

    def setup_build_environment(self, env):
        env.set("JAVA_HOME", self.spec["openjdk"].prefix)

    def install(self, spec, prefix):
        python = spec["python"].command
        python(
            "setup.py",
            "install",
            f"--prefix={prefix}",
            "--antlr-runtime=static",
        )

    @run_after("install")
    def check_antlr_parser(self):
        so = find(self.prefix, "libparse_fasm.so")
        tup = find(self.prefix, "antlr_to_tuple*.so")
        if not so or not tup:
            raise InstallError(
                "ANTLR parser libraries missing "
                f"(libparse_fasm={so}, antlr_to_tuple={tup})"
            )
