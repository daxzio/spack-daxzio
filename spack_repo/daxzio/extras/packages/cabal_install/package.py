# Copyright 2013-2023 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack.package import *


class CabalInstall(Package):
    """cabal-install: the command-line interface for Cabal and Hackage.

    Builds from source using bootstrap.py (no pre-existing cabal-install needed).
    """

    homepage = "https://www.haskell.org/cabal/"
    url = "https://github.com/haskell/cabal/archive/refs/tags/cabal-install-v3.16.1.0.tar.gz"

    version(
        "3.16.1.0",
        sha256="d06558ebc56e75e713698b00e2079809f846f06f31cd58401309886a2b84390b",
    )

    # Bootstrap needs GHC. Use ghc-bootstrap (binary) for fast install.
    depends_on("ghc-bootstrap@9.2.8:9.6", type="build")
    depends_on("python@3:", type="build")
    depends_on("zlib")

    def _ghc_spec(self):
        return self.spec["ghc-bootstrap"]

    def _bootstrap_plan_for_ghc(self, version):
        """Select bootstrap plan file matching GHC version."""
        ver_str = str(version)
        if ver_str.startswith("9.6"):
            return "linux-9.6.7.json"
        if ver_str.startswith("9.4"):
            return "linux-9.4.8.json"
        if ver_str.startswith("9.2"):
            return "linux-9.2.8.json"
        if ver_str.startswith("9.8"):
            return "linux-9.8.4.json"
        if ver_str.startswith("9.10"):
            return "linux-9.10.2.json"
        if ver_str.startswith("9.12"):
            return "linux-9.12.2.json"
        raise RuntimeError(f"No bootstrap plan for GHC {ver_str}")

    def setup_build_environment(self, env):
        ghc_spec = self._ghc_spec()
        ghc_exe = join_path(ghc_spec.prefix.bin, "ghc")
        env.set("GHC", ghc_exe)
        env.prepend_path("PATH", ghc_spec.prefix.bin)
        # zlib is used by the Haskell zlib package during bootstrap
        zlib_prefix = self.spec["zlib"].prefix
        for subdir in ("lib", "lib64"):
            pcdir = join_path(zlib_prefix, subdir, "pkgconfig")
            env.prepend_path("PKG_CONFIG_PATH", pcdir)

    def install(self, spec, prefix):
        ghc_spec = self._ghc_spec()
        ghc_exe = join_path(ghc_spec.prefix.bin, "ghc")
        plan = self._bootstrap_plan_for_ghc(ghc_spec.version)
        plan_path = join_path(self.stage.source_path, "bootstrap", plan)

        # Must run from repo root so bootstrap finds local packages (Cabal-syntax, etc.)
        with working_dir(self.stage.source_path):
            python(
                join_path("bootstrap", "bootstrap.py"),
                "-w",
                ghc_exe,
                "-d",
                plan_path,
                f"-j{make_jobs}",
                "--no-archive",
                "build",
            )

        cabal_bin = join_path(self.stage.source_path, "_build", "bin", "cabal")
        mkdirp(prefix.bin)
        install(cabal_bin, prefix.bin)
