# Copyright 2013-2026 Lawrence Livermore National Security, LLC and other
# Spack Project Developers. See the top-level COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.autotools import AutotoolsPackage

from spack.package import *


class Gtkwave(AutotoolsPackage):
    """GTKWave is a GTK+ waveform viewer for VCD, EVCD, FST, LXT, LXT2, VZT,
    and GHW files.
    """

    homepage = "https://gtkwave.github.io/gtkwave/"
    git = "https://github.com/gtkwave/gtkwave.git"

    maintainers("davekeeshan")

    license("GPL-2.0-or-later")

    # v3.3.116, the newest tag. The GTK 3 sources live in gtkwave3-gtk3/.
    version("2026.10.27", commit="c05122be0a56ad75bb5947ae4fcabaf6e1d7c999")

    depends_on("c", type="build")
    depends_on("cxx", type="build")

    depends_on("gperf", type="build")
    depends_on("pkgconfig", type="build")

    depends_on("gtkplus@3:")
    # GTK only needs Mesa as an OpenGL provider. Mesa's LLVM backend looks for
    # {prefix}/bin/llvm-config, which Debian's multi-version externals do not ship.
    depends_on("mesa~llvm", when="platform=linux")
    depends_on("tcl@8.4:8")
    depends_on("tk")
    depends_on("zlib-api")
    depends_on("bzip2")
    depends_on("xz")
    depends_on("judy")
    depends_on("libtirpc")

    # Tag v3.3.116 keeps configure inside the GTK 3 tree, not at the repo root.
    configure_directory = "gtkwave3-gtk3"
    build_directory = "gtkwave3-gtk3"

    def flag_handler(self, name, flags):
        # vzt_*.c includes <rpc/types.h>, and the viewer link line does not
        # get the libtirpc flags that configure records for the helper tools.
        if name == "cflags":
            flags.append(f"-I{join_path(self.spec['libtirpc'].prefix.include, 'tirpc')}")
        elif name == "ldlibs":
            flags.append("-ltirpc")
        return self.inject_flags(name, flags)

    def configure_args(self):
        spec = self.spec
        args = [
            "--enable-gtk3",
            "--enable-judy",
            "--disable-mime-update",
            "--with-tirpc",
            f"--with-tcl={spec['tcl'].libs.directories[0]}",
            f"--with-tk={spec['tk'].libs.directories[0]}",
        ]
        if spec.target.family in ("x86_64", "x86"):
            args.append("--enable-struct-pack")
        return args
