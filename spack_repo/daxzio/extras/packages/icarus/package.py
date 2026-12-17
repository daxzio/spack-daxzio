from spack.package import *
from spack_repo.builtin.packages.icarus.package import Icarus as BuiltinIcarus


class Icarus(BuiltinIcarus):
    """Icarus Verilog - extended with additional versions."""

    version("2026.12.15", commit="57dd3ce710d005ed811e1351a6ae94957ff91bf9")
    version("2026.12.07", commit="ec8436c17bf39436bbcf3fd271b0b05820ef2dc6")
    version("2026.02.20", commit="9b44d55e9a568173e8264f882280775346fdff81")
