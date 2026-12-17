# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.autotools import AutotoolsPackage

from spack.package import *


class Verilator4(AutotoolsPackage):
    """Verilator with four-state (X/Z) simulation enabled by default.

    An independent build of Verilator from Antmicro's four-state development
    branch (upstream PR verilator/verilator#7193), which is not merged yet.
    Four-state logic is enabled unless ``--no-fourstate`` is given, so
    uninitialized and high-impedance values propagate as ``x`` and ``z``
    rather than being forced to ``0`` and ``1``.

    The upstream implementation is experimental and incomplete: constructs it
    does not support yet fail during verilation instead of silently degrading
    to two-state behaviour.
    """

    homepage = "https://www.veripool.org/projects/verilator"
    git = "https://github.com/antmicro/verilator.git"

    maintainers("davekeeshan")

    license("LGPL-3.0-only")

    version("2026.09.18", commit="5e132f32db577b3d596b66ce6378ac224ffa38d3")
    version("2026.06.05", commit="dbb8aedaa478389639295e40f16dbc7183d10b48")

    depends_on("c", type="build")
    depends_on("cxx", type="build")

    depends_on("autoconf", type="build")
    depends_on("automake", type="build")
    depends_on("libtool", type="build")
    depends_on("help2man", type="build")
    depends_on("bison", type="build")
    depends_on("flex")
    depends_on("perl", type=("build", "run"))
    depends_on("ccache", type=("build", "run"))

    conflicts("%gcc@:6", msg="C++14 support required")

    # Turn four-state logic on by default and drop the FUTURE warning that
    # would otherwise abort every run with "--fourstate is not supported".
    patch("fourstate-default.patch", level=1, when="@:2026.06.05")
    patch("fourstate-default-2026.09.patch", level=1, when="@2026.09.18:")

    # We need to fix the CXX and LINK paths, as they point to the spack
    # wrapper scripts which aren't usable without spack
    filter_compiler_wrappers("verilated.mk", relative_root="include")
    filter_compiler_wrappers("verilated.mk", relative_root="share/verilator/include")

    def autoreconf(self, spec, prefix):
        autoconf()

    # verilator requires access to its shipped scripts (bin) and include
    # but the standard make doesn't put it in the correct places
    @run_before("install")
    def install_include(self):
        install_tree("include", prefix.include)
        install_tree("bin", prefix.bin)

    @run_after("install")
    def install_alias(self):
        # Keep the four-state build callable under its own name when the
        # ordinary verilator is loaded in the same environment.
        with working_dir(self.prefix.bin):
            symlink("verilator", "verilator4")
