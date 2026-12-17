# Copyright 2013-2023 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack.package import *
from spack_repo.builtin.build_systems.makefile import MakefilePackage


class Sv2v(MakefilePackage):
    """sv2v converts SystemVerilog (IEEE 1800-2017) to Verilog (IEEE 1364-2005),
    with an emphasis on supporting synthesizable language constructs."""

    homepage = "https://ghdl.github.io/ghdl"
    git = "https://github.com/zachjs/sv2v.git"
    url = "https://github.com/zachjs/sv2v/archive/refs/tags/v0.0.13.tar.gz"

    license("GPL-2.0-or-later")

    maintainers("davekeeshan")

    version("master", branch="master")
    version("0.0.13.1", commit="6662fa5da71f87797598060f17728b284b99a9fc")
    version(
        "0.0.13",
        sha256="4ce7df8c6fa3857da6a2b69343c29e7c627a4283090f2b07221aa9ef956a88c8",
    )

    depends_on("stack", type="build")
    # The GHC that stack downloads links every executable (including its own
    # Setup.hs shim) against -lgmp. It invokes gcc directly, bypassing Spack's
    # compiler wrapper, so the system needs libgmp.so (libgmp-dev) unless we
    # point it at Spack's gmp explicitly.
    depends_on("gmp", type=("build", "link"))

    def setup_build_environment(self, env):
        env.prepend_path("LIBRARY_PATH", self.spec["gmp"].prefix.lib)

    def setup_build_environment(self, env):
        # Stack can emit Unicode in diagnostics; avoid Spack's default C locale.
        env.set("LC_ALL", "C.UTF-8")
        env.set("LANG", "C.UTF-8")

    def build(self, spec, prefix):
        # Equivalent to upstream's `make`, plus gmp search/rpath so the
        # installed binary loads Spack's libgmp rather than the system's.
        gmp_lib = spec["gmp"].prefix.lib
        mkdirp("bin")
        stack = which("stack", required=True)
        stack(
            "install",
            "--install-ghc",
            "--local-bin-path",
            "bin",
            f"--extra-lib-dirs={gmp_lib}",
            f"--extra-include-dirs={spec['gmp'].prefix.include}",
            f"--ghc-options=-optl-Wl,-rpath,{gmp_lib}",
        )

    def install(self, spec, prefix):
        # Custom installation if 'make install' isn't supported
        mkdirp(prefix.bin)
        install("bin/sv2v", prefix.bin)
