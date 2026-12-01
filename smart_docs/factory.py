"""Factory: choose the Document class by file extension. New formats are registered, not hard-coded."""

from __future__ import annotations

from pathlib import Path
from typing import Callable

from smart_docs.document import Document, ImageDocument, TextDocument
from smart_docs.ocr import OcrEngine, TesseractAdapter

Creator = Callable[[Path], Document]

TEXT_EXTENSIONS = (".txt", ".md")
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".tif", ".tiff")


class DocumentFactory:
    """.txt/.md -> TextDocument; .png/.jpg/.jpeg/.tif/.tiff -> ImageDocument with the factory's OCR
    (TesseractAdapter if none is given); anything else -> ValueError.

    A registry (extension -> creator) replaces an if/elif chain: a new format is one ``register``
    call, and this class does not change (open/closed principle).
    """

    def __init__(self, ocr: OcrEngine | None = None):
        self.ocr: OcrEngine = ocr if ocr is not None else TesseractAdapter()
        self._creators: dict[str, Creator] = {}
        for ext in TEXT_EXTENSIONS:
            self.register(ext, TextDocument)
        for ext in IMAGE_EXTENSIONS:
            self.register(ext, self._image)

    def _image(self, path: Path) -> Document:
        return ImageDocument(path, self.ocr)

    @staticmethod
    def _normalize(extension: str) -> str:
        ext = extension.strip().lower()
        if not ext or ext == ".":
            raise ValueError("extension must not be empty")
        return ext if ext.startswith(".") else "." + ext

    def register(self, extension: str, creator: Creator) -> None:
        if not callable(creator):
            raise TypeError("creator must be callable")
        self._creators[self._normalize(extension)] = creator

    def create(self, path: str | Path) -> Document:
        path = Path(path)
        creator = self._creators.get(path.suffix.lower())
        if creator is None:
            known = ", ".join(sorted(self._creators))
            raise ValueError(f"unsupported file type {path.suffix or '(none)'!r} for {path.name}; known: {known}")
        return creator(path)
