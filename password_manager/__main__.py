"""Entry point: ``python -m password_manager`` (CLI) or ``--gui`` for Tkinter."""

import sys

from .cli import main as cli_main
from .gui import main as gui_main


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if "--gui" in argv:
        gui_main()
        return 0
    return cli_main(argv)


if __name__ == "__main__":
    sys.exit(main())
