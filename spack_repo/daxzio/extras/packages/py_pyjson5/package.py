# Copyright Spack Project Developers. See COPYRIGHT file for details.
#
# SPDX-License-Identifier: (Apache-2.0 OR MIT)

from spack_repo.builtin.build_systems.python import PythonPackage

from spack.package import *


class PyPyjson5(PythonPackage):
    """Python implementation of the JSON5 data format (Kijewski fork).

    Required by Project X-Ray Python libraries. This is distinct from the
    unrelated py-json5 Spack package (dpranke/json5 on PyPI).
    """

    homepage = "https://github.com/Kijewski/pyjson5"
    git = "https://github.com/Kijewski/pyjson5.git"

    maintainers("davekeeshan")

    license("MPL-2.0")

    # The C++ extension includes third-party/fast_float from a git submodule.
    version("main", branch="main", submodules=True)
    version(
        "2.1.0",
        tag="v2.1.0",
        commit="bc9d0d7f4465bdf9a066cbbce08cb16712e554e6",
        submodules=True,
    )

    depends_on("python@3.8:", type=("build", "run"))
    depends_on("py-setuptools@61:", type="build")
    depends_on("py-cython@3.1:3", type="build")
