"""Mencegah aplikasi dihentikan lewat Ctrl+C atau Ctrl+Break."""
import builtins
import signal
import sys

_input_asli = builtins.input


def _input_aman(prompt=""):
    """input() yang tidak crash saat Ctrl+C / Ctrl+Z ditekan di Windows."""
    while True:
        try:
            return _input_asli(prompt)
        except EOFError:
            if not sys.stdin.isatty():
                raise
            print()


def kunci_ctrl_c():
    """Panggil sekali saat aplikasi mulai."""
    signal.signal(signal.SIGINT, signal.SIG_IGN)
    if hasattr(signal, "SIGBREAK"):  # hanya ada di Windows
        signal.signal(signal.SIGBREAK, signal.SIG_IGN)
    builtins.input = _input_aman