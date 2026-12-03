"""Replaceable image backend contract. No bundled network / paid backend."""
from dataclasses import dataclass
from typing import Protocol

@dataclass(frozen=True)
class ImageRequest:
    positive: str
    negative: str = ''
    seed: int = 0

class ImageAdapter(Protocol):
    def generate(self, request: ImageRequest) -> dict:
        """Return status, image_paths, backend, and provenance; never claim images without files."""
        ...

class DisabledAdapter:
    def generate(self, request: ImageRequest) -> dict:
        return {'status': 'not_connected', 'backend': 'disabled', 'image_paths': [],
                'message': 'No images generated. Connect your own local backend explicitly.'}

ADAPTERS = {'disabled': DisabledAdapter}

def get_adapter(name='disabled'):
    if name not in ADAPTERS:
        raise ValueError('Unknown image adapter: ' + name)
    return ADAPTERS[name]()
