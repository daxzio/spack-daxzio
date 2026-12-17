# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

import os

from spack_repo.builtin.build_systems.generic import Package

from spack.package import *


class PrjxrayDb(Package):
    """Prebuilt Project X-Ray device databases for Xilinx 7-series FPGAs.

    Device pin maps, segbits, and part metadata used by nextpnr-xilinx
    (chipdb generation) and prjxray (FASM to bitstream conversion).
    """

    homepage = "https://github.com/openXC7/prjxray-db"
    git = "https://github.com/openXC7/prjxray-db.git"

    maintainers("davekeeshan")

    license("CC0-1.0")

    version("master", branch="master")
    version("0.9.1", tag="0.9.1")

    def install(self, spec, prefix):
        db_root = join_path(prefix, "share", "prjxray-db")
        mkdirp(db_root)
        for entry in os.listdir("."):
            if entry.startswith("."):
                continue
            src = join_path(".", entry)
            if os.path.isdir(src):
                dest = join_path(db_root, entry)
                install_tree(src, dest)
                self._complete_family_parts(dest)

    def _complete_family_parts(self, family_dir):
        """Fill missing package mappings and copy fabric part.yaml onto stub parts.

        Upstream sometimes adds a package directory (e.g. xc7s25csga225-1) with
        only device/package metadata, while fasm2frames needs mapping/parts.yaml
        and xc7frames2bit needs the long ``!<xilinx/xc7series/part>`` geometry.
        """
        mapping = join_path(family_dir, "mapping", "parts.yaml")
        if not os.path.isfile(mapping):
            return

        with open(mapping) as fh:
            mapped = fh.read()

        extra = []
        for name in os.listdir(family_dir):
            part_yaml = join_path(family_dir, name, "part.yaml")
            if not os.path.isfile(part_yaml):
                continue
            with open(part_yaml) as fh:
                text = fh.read()
            if text.lstrip().startswith("!<xilinx/xc7series/part>"):
                continue

            info = {}
            for line in text.splitlines():
                if ":" not in line:
                    continue
                key, val = line.split(":", 1)
                info[key.strip()] = val.strip().strip("'\"")
            device = info.get("device")
            package = info.get("package", "")
            speed = info.get("speedgrade", "").lstrip("-")
            if device and f"{name}:" not in mapped:
                extra.append(
                    f"{name}:\n  device: {device}\n  package: {package}\n  speedgrade: '{speed}'\n"
                )

            donor = None
            for other in os.listdir(family_dir):
                other_yaml = join_path(family_dir, other, "part.yaml")
                if other == name or not device or not other.startswith(device):
                    continue
                if not os.path.isfile(other_yaml):
                    continue
                with open(other_yaml) as fh:
                    if fh.read(40).lstrip().startswith("!<xilinx/xc7series/part>"):
                        donor = other_yaml
                        break
            if donor:
                copy(donor, part_yaml)

        if extra:
            with open(mapping, "a") as fh:
                fh.write("\n")
                fh.write("\n".join(extra))
                fh.write("\n")

    def setup_run_environment(self, env):
        env.set("PRJXRAY_DB_DIR", join_path(self.prefix, "share", "prjxray-db"))
