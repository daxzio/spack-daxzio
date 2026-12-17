# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import os

from spack_repo.builtin.build_systems.cmake import CMakePackage

from spack.package import *


class Prjxray(CMakePackage):
    """Project X-Ray: documentation and tools for Xilinx 7-series bitstreams.

    Installs the C++ bitstream utilities (xc7frames2bit, bitread, xc7patch)
    and Python libraries/scripts needed to convert nextpnr-xilinx FASM output
    into a .bit file. Vivado is not required for this consumer build.
    """

    homepage = "https://github.com/openXC7/prjxray"
    git = "https://github.com/openXC7/prjxray.git"

    maintainers("davekeeshan")

    license("ISC")

    version("master", branch="master", submodules=True)
    version(
        "0.9.2",
        commit="78d98b98dc189a89cd1def61cee7c938f51bc6e5",
        submodules=True,
    )

    depends_on("c", type="build")
    depends_on("cxx", type="build")
    depends_on("cmake@3.14:", type="build")
    depends_on("git", type="build")
    depends_on("python@3.9:", type=("build", "run"))
    depends_on("py-fasm", type="run")
    depends_on("py-textx", type="run")
    depends_on("py-intervaltree", type="run")
    depends_on("py-pyjson5", type="run")
    depends_on("py-pyyaml", type="run")
    depends_on("py-simplejson", type="run")
    depends_on("py-numpy", type="run")
    depends_on("prjxray-db@master", type="run")

    def patch(self):
        filter_file("VERSION 3.5.0", "VERSION 3.14.0", "CMakeLists.txt")
        filter_file("VERSION 3.0.2", "VERSION 3.14.0", "third_party/gflags/CMakeLists.txt")
        filter_file("VERSION 2.8.12", "VERSION 3.14.0", "third_party/cctz/CMakeLists.txt")

    def setup_build_environment(self, env):
        env.append_flags(
            "CXXFLAGS",
            "-include stdint.h -Wno-free-nonheap-object -Wno-deprecated",
        )

    def _python_dep_paths(self):
        platlib = self.spec["python"].package.platlib
        paths = [join_path(self.prefix, "share", "prjxray", "python")]
        seen = set(paths)
        for dep in self.spec.traverse(deptype="run"):
            site = join_path(dep.prefix, platlib)
            if site not in seen and os.path.isdir(site):
                seen.add(site)
                paths.append(site)
        return paths

    @run_after("install")
    def install_python_bits(self):
        py_root = join_path(self.prefix, "share", "prjxray", "python")
        mkdirp(py_root)
        install_tree("prjxray", join_path(py_root, "prjxray"))

        scripts = join_path(self.prefix, "share", "prjxray", "scripts")
        mkdirp(scripts)
        bindir = self.prefix.bin
        mkdirp(bindir)
        python = self.spec["python"].command.path
        path_literal = ", ".join(repr(p) for p in self._python_dep_paths())

        for script in ("fasm2frames.py", "bit2fasm.py"):
            real = join_path(scripts, script)
            install(join_path("utils", script), real)
            dst = join_path(bindir, script.replace(".py", ""))
            with open(dst, "w") as out:
                out.write(
                    f"#!{python}\n"
                    "import sys\n"
                    f"sys.path[0:0] = [{path_literal}]\n"
                    "import runpy\n"
                    f"runpy.run_path({real!r}, run_name='__main__')\n"
                )
            set_executable(dst)
            filter_shebang(dst)

    def setup_run_environment(self, env):
        py_root = join_path(self.prefix, "share", "prjxray", "python")
        env.prepend_path("PYTHONPATH", py_root)
        for path in self._python_dep_paths()[1:]:
            env.prepend_path("PYTHONPATH", path)
        env.set("PRJXRAY_PYTHON_DIR", py_root)
        env.set("XRAY_DIR", self.prefix)
        env.set("PRJXRAY_DB_DIR", join_path(self.spec["prjxray-db"].prefix, "share", "prjxray-db"))
