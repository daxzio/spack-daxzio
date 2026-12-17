# Copyright 2013-2023 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import os

from spack.package import *


class Ghc(Package):
    """The Glasgow Haskell Compiler (GHC) - built from source using ghc-bootstrap."""

    homepage = "https://www.haskell.org/ghc/"
    url = "https://downloads.haskell.org/~ghc/9.6.7/ghc-9.6.7-src.tar.xz"

    version(
        "9.6.7",
        sha256="d053bf6ce1d588a75cfe8c9316269486e9d8fb89dcdf6fd92836fa2e3df61305",
    )

    # GHC 9.6+ requires GHC 9.2+ as bootstrap. Use 9.2.8 to match available
    # Hadrian bootstrap plans (plan-bootstrap-9_2_8); 9.6.7 bootstrap has
    # version mismatches with the 9.6.6 plan (base 4.18.3 vs 4.18.2).
    depends_on("ghc-bootstrap@9.2.8", type="build")
    depends_on("python@3:", type="build")
    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("perl", type="build")
    depends_on("gmp")
    depends_on("libffi")
    depends_on("ncurses")

    def setup_build_environment(self, env):
        bootstrap = self.spec["ghc-bootstrap"]
        env.set("GHC", join_path(bootstrap.prefix.bin, "ghc"))
        env.prepend_path("PATH", bootstrap.prefix.bin)
        # Hadrian manages package DBs internally; avoid polluting with external config
        for var in ("GHC_PACKAGE_PATH", "HASKELL_PACKAGE_SANDBOX"):
            env.unset(var)
        # GHC/Hadrian tools expect UTF-8; avoid "invalid byte sequence" errors
        env.set("LANG", "en_US.UTF-8")
        env.set("LC_ALL", "en_US.UTF-8")
        # GHC build needs to find gmp, libffi, ncurses
        env.prepend_path("LD_LIBRARY_PATH", self.spec["gmp"].prefix.lib)
        env.prepend_path("LD_LIBRARY_PATH", self.spec["libffi"].prefix.lib)
        env.prepend_path("LD_LIBRARY_PATH", self.spec["ncurses"].prefix.lib)

    def _bootstrap_plan_for_version(self, version):
        """Select Hadrian bootstrap plan matching ghc-bootstrap version."""
        ver_str = str(version)
        # Map bootstrap version to available plan file (use nearest)
        if ver_str.startswith("9.6"):
            return "plan-bootstrap-9_6_6.json"
        if ver_str.startswith("9.2"):
            return "plan-bootstrap-9_2_8.json"
        if ver_str.startswith("9.4"):
            return "plan-bootstrap-9_4_8.json"
        raise RuntimeError(f"No Hadrian bootstrap plan for ghc-bootstrap {ver_str}")

    def _bootstrap_hadrian(self):
        """Build Hadrian using bootstrap.py (no cabal-install needed)."""
        bootstrap = self.spec["ghc-bootstrap"]
        ghc_exe = join_path(bootstrap.prefix.bin, "ghc")
        plan = self._bootstrap_plan_for_version(bootstrap.version)
        hadrian_bootstrap = join_path(self.stage.source_path, "hadrian", "bootstrap")
        with working_dir(hadrian_bootstrap):
            python(
                "bootstrap.py",
                "-w",
                ghc_exe,
                "-d",
                plan,
            )

    def _get_hadrian_path(self):
        return join_path(
            self.stage.source_path,
            "hadrian",
            "bootstrap",
            "_build",
            "bin",
            "hadrian",
        )

    def install(self, spec, prefix):
        # 1. Bootstrap Hadrian (downloads deps from Hackage, builds with GHC)
        self._bootstrap_hadrian()
        hadrian = self._get_hadrian_path()
        ghc_exe = join_path(spec["ghc-bootstrap"].prefix.bin, "ghc")

        # 2. Configure GHC (GHC env var set in setup_build_environment)
        with working_dir(self.stage.source_path):
            configure = Executable("./configure")
            configure(f"--prefix={prefix}")

        # 3. Build GHC with Hadrian (skip docs for speed)
        with working_dir(self.stage.source_path):
            hadrian_exe = Executable(hadrian)
            hadrian_exe(
                f"-j{make_jobs}",
                "--flavour=perf",
                "--docs=none",
                "-w",
                ghc_exe,
                "binary-dist-dir",
            )

        # 4. Install from the binary-dist-dir output
        bindist_base = join_path(self.stage.source_path, "_build", "bindist")
        bindist_dirs = [d for d in os.listdir(bindist_base) if d.startswith("ghc-")]
        if not bindist_dirs:
            raise RuntimeError(
                "Hadrian binary-dist-dir produced no output in " + bindist_base
            )
        install_tree(join_path(bindist_base, bindist_dirs[0]), prefix)
