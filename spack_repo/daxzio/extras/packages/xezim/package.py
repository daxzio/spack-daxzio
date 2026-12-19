# Copyright 2013-2024 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack.package import *

from spack_repo.builtin.build_systems.cargo import CargoPackage


class Xezim(CargoPackage):
    """Open-source SystemVerilog simulator written in Rust.

    Event-driven, 4-state, IEEE 1800-2023, with UVM, DPI, and VPI.
    """

    homepage = "https://github.com/aionhw/xezim"
    git = "https://github.com/aionhw/xezim.git"

    maintainers("davekeeshan")

    license("Apache-2.0 OR MIT")

    version("main", branch="main")
    version(
        "0.11.8",
        tag="0.11.8",
        commit="535e2ee81fd1dc5cd2fd7abe6e623cc8d768b46e",
    )
    version(
        "0.11.7",
        tag="0.11.7",
        commit="76251c0944e711b69c714ae98bee1e0fe636d98d",
    )
    version(
        "0.11.6",
        tag="0.11.6",
        commit="df09d68bfb3fd1c525937bd97b30dcd6ec328d7e",
    )
    version(
        "0.11.5",
        tag="0.11.5",
        commit="20cdd4d9a62787a4b939d2676e8be8f9129427d9",
    )
    version(
        "0.11.4",
        tag="0.11.4",
        commit="e8266416d52b0bed45c0b78b8b7db39098221391",
    )
    version(
        "0.11.3",
        tag="0.11.3",
        commit="058f2bba58648452e5799d17572356ebcae7d163",
    )
    version(
        "0.11.2",
        tag="0.11.2",
        commit="6fe99100cf4cb027216561a0fa48c038d1ecd3a0",
    )
    version(
        "0.11.1",
        tag="0.11.1",
        commit="b3994794dbf7560be7c73ab37bcaf6269f696320",
    )
    version(
        "0.11.0",
        tag="0.11.0",
        commit="6558a1e64e251cbd8d0c4e936860af268cf7e04f",
    )

    depends_on("rust@1.100:", type="build", when="@0.11.6:")
    depends_on("rust@1.92:", type="build", when="@:0.11.5")
    depends_on("c", type="build")
    depends_on("git", type="build")
    depends_on("gmake", type="build")
    # The committed .cargo/config.toml sets CC=clang and points the linker at
    # .cargo/clang-linker.sh, which exec's the clang driver. Upstream requires
    # clang on PATH, so ask Spack for one instead of relying on the system.
    # +lld is required: at @19: the offload/libomptarget defaults conflict with
    # ~lld, which otherwise backtracks the concretizer to llvm@18.
    # ~z3 is required: LLVM_ENABLE_Z3_SOLVER puts z3::libz3 into the exported
    # link interface of LLVMSupport, but the nested runtimes configure
    # (compiler-rt/libcxx/libunwind/openmp) never calls find_package(Z3), so
    # LLVMExports.cmake fails with "target z3::libz3 not found".
    depends_on(
        "llvm@23.1.7+clang+lld+lldb+polly~z3+utils~python~flang~mlir~cuda"
        " targets=all compiler-rt=runtime libcxx=runtime libunwind=runtime",
        type="build",
    )
    # Pinned snapshot. An unversioned dep would select the main branch.
    depends_on("accellera-uvm@1.0", type=("build", "run"))

    def _uvm_dir(self):
        return join_path(self.spec["accellera-uvm"].prefix, "share", "uvm")

    def setup_build_environment(self, env):
        # xezim-core is a pinned git dependency; libgit2 often fails on GitHub.
        env.set("CARGO_NET_GIT_FETCH_WITH_CLI", "true")
        # cc-rs may default to llvm-ar with newer Spack rust; there is no llvm-ar on PATH.
        ar = which("ar", required=True)
        ranlib = which("ranlib", required=True)
        env.set("AR", ar.path)
        env.set("RANLIB", ranlib.path)
        # build.rs clones UVM unless this is set. The tree is for -uvm at run time.
        env.set("XEZIM_UVM_DIR", self._uvm_dir())

    def setup_run_environment(self, env):
        env.set("XEZIM_UVM_DIR", self._uvm_dir())
