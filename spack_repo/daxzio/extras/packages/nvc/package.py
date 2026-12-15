import os

from spack.package import *
from spack_repo.builtin.build_systems.autotools import AutotoolsPackage


class Nvc(AutotoolsPackage):
    """NVC is a VHDL compiler and simulator."""

    homepage = "https://www.nickg.me.uk/nvc/"
    git = "https://github.com/nickg/nvc.git"
    url = "https://github.com/nickg/nvc/archive/refs/tags/r1.18.1.tar.gz"
    license("GPL-3.0-or-later")

    maintainers("davekeeshan")

    version("master", branch="master")

    version(
        "1.23.1",
        sha256="2ab99ecfbb33e358098a5fa6f48350aac1fe5607a150219f5cfdd5c5ac7080ee",
    )
    version(
        "1.18.1",
        sha256="9bf856b2fb8916bea0082762a642bf259b87fcff1eeda1aa3382451c38a8e2f9",
    )

    depends_on("autoconf", type="build")
    depends_on("automake", type="build")
    depends_on("libtool", type="build")
    depends_on("llvm@18:", type=("build", "link"))

    build_directory = "build"

    def llvm_config(self):
        """Path to llvm-config for a Spack LLVM or a Debian multi-version install."""
        llvm = self.spec["llvm"]
        major = str(llvm.version.up_to(1))
        candidates = [
            str(llvm.prefix.bin.join("llvm-config")),
            str(llvm.prefix.bin.join(f"llvm-config-{major}")),
            join_path(str(llvm.prefix), "lib", f"llvm-{major}", "bin", "llvm-config"),
        ]
        for path in candidates:
            if os.path.isfile(path):
                return path
        raise InstallError(
            "Could not find llvm-config for {0}. Looked for: {1}".format(
                llvm, ", ".join(candidates)
            )
        )

    def autoreconf(self, spec, prefix):
        autoreconf = which("autoreconf")
        autoreconf("-fiv")

    def setup_build_environment(self, env):
        """Set up build environment to find LLVM."""
        llvm_config = self.llvm_config()
        env.prepend_path("PATH", os.path.dirname(llvm_config))
        libdir = Executable(llvm_config)("--libdir", output=str).strip()
        env.prepend_path("LD_LIBRARY_PATH", libdir)

    def configure_args(self):
        """Arguments to pass to configure."""
        args = []

        args.append(f"--with-llvm={self.llvm_config()}")
        args.append("--enable-llvm")

        args.append("--enable-static-llvm")

        return args