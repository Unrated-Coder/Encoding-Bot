import importlib
import logging

LOGGER = logging.getLogger(__name__)


def _has_module(name: str) -> bool:
    try:
        importlib.import_module(name)
        return True
    except Exception:
        return False


HAS_CBGRAM = _has_module("cbgram")
HAS_CBCRYPTO = _has_module("cbcrypto")


def get_mtproto_backend():
    """Return (backend_name, client_cls) preferring cbgram + cbcrypto for fast DL/UL."""
    if HAS_CBGRAM:
        try:
            cbgram_mod = importlib.import_module("cbgram")
            return ("cbgram", cbgram_mod.Client)
        except Exception as e:
            LOGGER.warning(f"cbgram import failed, falling back to hydrogram: {e}")
    hydro_mod = importlib.import_module("hydrogram")
    return ("hydrogram", hydro_mod.Client)


def log_transfer_engine_status(logger=None):
    log = logger or LOGGER
    if HAS_CBGRAM and HAS_CBCRYPTO:
        log.info("Fast transfer engine active: cbgram + cbcrypto (Rust core DL/UL).")
    elif HAS_CBGRAM:
        log.warning("cbgram loaded, but cbcrypto is missing. Install cbcrypto for maximum DL/UL speed.")
    elif HAS_CBCRYPTO:
        log.info("cbcrypto detected (Rust core). Install cbgram to enable the full fast MTProto engine.")
    else:
        log.info("Using hydrogram fallback engine. Install cbgram and cbcrypto for fast Rust DL/UL speed.")
