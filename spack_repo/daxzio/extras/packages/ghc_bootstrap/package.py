# Copyright 2013-2023 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import platform

from spack.package import *


class GhcBootstrap(Package):
    """Binary bootstrap GHC (Glasgow Haskell Compiler).

    Used to bootstrap GHC from source. These are pre-built binaries from
    downloads.haskell.org. Update versions as bootstrapping requirements change
    for new GHC releases (e.g. GHC 9.6+ requires 9.2+ bootstrap).
    """

    homepage = "https://www.haskell.org/ghc/"
    url = "https://downloads.haskell.org/~ghc/9.2.8/ghc-9.2.8-x86_64-deb10-linux.tar.xz"

    # Binary releases for Linux and macOS.
    # Use deb10-linux for Linux (glibc-based, works on most distros).
    ghc_releases = {
        "9.6.7": {
            "linux": {
                "x86_64": "a9ba017398fe683a8b87060dcf5bde81e2437d83ca8c41add0dbdceebd0a28ce",
                "aarch64": "3cfa843687856de304a946dbe849a497c4fdad021f0275628b8ca7b55ccf8082",
            },
            "darwin": {
                "x86_64": "f14fcb0b9be4ae7f6d71f4069cccecb9dce2c8c39a8596afde7e5de171ca03e5",
                "aarch64": "40ad004d8fa19f31798ce2739757b3c757b9735ddbe81cebfcc1356e6a3e31ab",
            },
        },
        "9.2.8": {
            "linux": {
                "x86_64": "10d1be25487bcf99ac8eb77beaa220c85e69f8c1106f4219ce019206ecc0ac51",
                "aarch64": "645433359d8ad9e7b286f85ef5111db1b787ee3712c24c5dfde7c62769aa59a4",
            },
            "darwin": {
                "x86_64": "eb78361feaf4277f627cbdc4b849849d09d175d0d878d28433719b7482db27f5",
                "aarch64": "34db9b19571905b08ca1e444b46490e7c19cb73a0fe778696fa6ec02ff8d3c4b",
            },
        },
    }

    # Normalize platform.machine() to GHC arch names
    ghc_targets = {
        "aarch64": "aarch64",
        "arm64": "aarch64",
        "amd64": "x86_64",
        "x86_64": "x86_64",
    }

    # GHC binary dist filename patterns per platform
    ghc_filenames = {
        "linux": {"x86_64": "x86_64-deb10-linux", "aarch64": "aarch64-deb10-linux"},
        "darwin": {"x86_64": "x86_64-apple-darwin", "aarch64": "aarch64-apple-darwin"},
    }

    os_name = platform.system().lower()
    target = ghc_targets.get(platform.machine().lower(), platform.machine().lower())

    for release in ghc_releases:
        if (
            os_name in ghc_releases[release]
            and target in ghc_releases[release][os_name]
        ):
            version(
                release,
                sha256=ghc_releases[release][os_name][target],
            )

    # GHC binary dists need GMP at runtime
    depends_on("gmp")
    depends_on("libffi")
    depends_on("ncurses")

    def url_for_version(self, version):
        if self.os_name not in ("linux", "darwin"):
            return None
        if (
            self.os_name not in self.ghc_filenames
            or self.target not in self.ghc_filenames[self.os_name]
        ):
            return None
        suffix = self.ghc_filenames[self.os_name][self.target]
        return f"https://downloads.haskell.org/~ghc/{version}/ghc-{version}-{suffix}.tar.xz"

    def install(self, spec, prefix):
        # GHC binary distributions contain configure + Makefile.in
        # Standard install: ./configure --prefix=X && make install
        configure = Executable("./configure")
        configure(f"--prefix={prefix}")
        make = Executable("make")
        make("install")
