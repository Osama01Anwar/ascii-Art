# core/accelerator.py
"""
Hardware Acceleration Layer
Tries CuPy (GPU) → Numba JIT (CPU) → Pure NumPy (fallback)
"""

import numpy as np
import os
import threading

_lock = threading.Lock()

# ─── Backend Detection ────────────────────────────────────────────────────────

def _probe_cupy() -> bool:
    try:
        import cupy as cp                           # type: ignore
        cp.array([1])                               # trigger actual CUDA init
        return True
    except Exception:
        return False

def _probe_numba() -> bool:
    try:
        from numba import njit, prange              # type: ignore
        return True
    except Exception:
        return False


class HWBackend:
    """Singleton that selects the best available compute backend."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            with _lock:
                if cls._instance is None:
                    obj = super().__new__(cls)
                    obj._init()
                    cls._instance = obj
        return cls._instance

    def _init(self):
        from config.settings import cfg
        self.gpu_ok   = cfg.use_gpu  and _probe_cupy()
        self.jit_ok   = cfg.use_jit  and _probe_numba()
        self._build_kernels()

        if self.gpu_ok:
            self.backend_name = "CUDA (GPU)"
        elif self.jit_ok:
            self.backend_name = "Numba JIT (CPU)"
        else:
            self.backend_name = "NumPy (CPU)"

        # CPU thread pool
        n = cfg.num_threads or os.cpu_count() or 4
        if self.jit_ok:
            from numba import set_num_threads        # type: ignore
            set_num_threads(n)
        self.num_threads = n

    # ─── Kernel Build ─────────────────────────────────────────────────────────

    def _build_kernels(self):
        if self.jit_ok:
            from numba import njit, prange           # type: ignore

            @njit(parallel=True, cache=True, fastmath=True)
            def _map_pixels_jit(gray: np.ndarray, palette: str, out: np.ndarray):
                n_chars = len(palette)
                rows, cols = gray.shape
                for r in prange(rows):
                    for c in range(cols):
                        idx = int(gray[r, c] * (n_chars - 1) / 255)
                        out[r, c] = idx
                return out

            self._map_jit = _map_pixels_jit

    # ─── Public API ───────────────────────────────────────────────────────────

    def pixels_to_indices(self, gray: np.ndarray, palette_len: int) -> np.ndarray:
        """
        Map a (H, W) uint8 gray image → (H, W) int array of palette indices.
        Uses the fastest available backend.
        """
        if self.gpu_ok:
            return self._gpu_map(gray, palette_len)
        elif self.jit_ok:
            return self._jit_map(gray, palette_len)
        else:
            return self._numpy_map(gray, palette_len)

    # ─── Implementations ──────────────────────────────────────────────────────

    def _gpu_map(self, gray: np.ndarray, palette_len: int) -> np.ndarray:
        import cupy as cp                            # type: ignore
        g = cp.asarray(gray)
        idx = (g.astype(cp.float32) * (palette_len - 1) / 255).astype(cp.int32)
        return cp.asnumpy(idx)

    def _jit_map(self, gray: np.ndarray, palette_len: int) -> np.ndarray:
        out = np.empty(gray.shape, dtype=np.int32)
        dummy_palette = " " * palette_len           # length carrier only
        self._map_jit(gray, dummy_palette, out)
        return out

    def _numpy_map(self, gray: np.ndarray, palette_len: int) -> np.ndarray:
        return (gray.astype(np.float32) * (palette_len - 1) / 255).astype(np.int32)

    # ─── Resize helper ────────────────────────────────────────────────────────

    def resize_frame(self, frame_bgr: np.ndarray, cols: int, rows: int) -> np.ndarray:
        import cv2
        return cv2.resize(frame_bgr, (cols, rows), interpolation=cv2.INTER_AREA)


# Module-level singleton
hw = HWBackend()