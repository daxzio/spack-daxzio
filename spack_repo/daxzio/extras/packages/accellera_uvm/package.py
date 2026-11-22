# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.generic import Package

from spack.package import *


class AccelleraUvm(Package):
    """Accellera UVM source releases for xezim -uvm.

    One checkout holds 1.1d, 1.2, 1800.2-2017, and 1800.2-2020. xezim selects
    a release with XEZIM_UVM_VERSION; otherwise it uses the newest present.
    """

    homepage = "https://github.com/nitronis/UVM"
    git = "https://github.com/nitronis/UVM.git"

    maintainers("davekeeshan")

    license("Apache-2.0")

    version("main", branch="main")
    version("1.0", commit="65a3ded36f7f752356de62669fd84e01f4cb0121")

    releases = ("1.1d", "1.2", "1800.2-2017", "1800.2-2020")

    def install(self, spec, prefix):
        uvm_root = join_path(prefix, "share", "uvm")
        mkdirp(uvm_root)
        for name in self.releases:
            install_tree(name, join_path(uvm_root, name))
