"""Prediction utilities for trained quality-inspection models."""

from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
from PIL import Image, UnidentifiedImageError
from tensorflow import keras


SUPPORTED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}


def privacy_safe_path(path: str | Path, root: str | Path | None = None) -> str:
    """Return a useful path without exposing unrelated parent directories."""
    candidate = Path(path)

    if root is not None:
        try:
            return str(candidate.resolve().relative_to(Path(root).resolve()))
        except ValueError:
            pass

    try:
        return str(candidate.resolve().relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(Path("<external>") / candidate.name)


@dataclass(frozen=True)
class InspectionResult:
    """Prediction details for one image."""

    image_path: str
    label: str
    confidence: float
    probability_ok: float
    probability_defective: float
    threshold: float

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class InspectionReport:
    """Successful predictions and files that could not be inspected."""

    results: list[InspectionResult]
    errors: list[dict[str, str]]

    @property
    def inspected_count(self) -> int:
        return len(self.results)

    @property
    def error_count(self) -> int:
        return len(self.errors)

    def to_dict(self) -> dict:
        return {
            "summary": {
                "inspected": self.inspected_count,
                "errors": self.error_count,
            },
            "results": [result.to_dict() for result in self.results],
            "errors": self.errors,
        }

    def save(self, output_path: str | Path, output_format: str = "json") -> Path:
        output_format = output_format.lower()
        if output_format not in {"json", "csv"}:
            raise ValueError("Output format must be 'json' or 'csv'.")

        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)

        if output_format == "json":
            path.write_text(
                json.dumps(self.to_dict(), indent=2),
                encoding="utf-8",
            )
        else:
            self._save_csv(path)

        return path

    def _save_csv(self, path: Path) -> None:
        fieldnames = [
            "status",
            "image_path",
            "label",
            "confidence",
            "probability_ok",
            "probability_defective",
            "threshold",
            "error",
        ]

        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=fieldnames)
            writer.writeheader()

            for result in self.results:
                row = result.to_dict()
                row.update({"status": "ok", "error": ""})
                writer.writerow(row)

            for error in self.errors:
                writer.writerow(
                    {
                        "status": "error",
                        "image_path": error["image_path"],
                        "error": error["error"],
                    }
                )


class QualityInspector:
    """Load a trained Keras model and inspect image files."""

    def __init__(
        self,
        model_path: str | Path | None = None,
        threshold: float = 0.5,
        model=None,
    ):
        if not 0.0 < threshold < 1.0:
            raise ValueError("Threshold must be greater than 0 and less than 1.")

        if model is None:
            if model_path is None:
                raise ValueError("A model path is required.")

            resolved_model_path = Path(model_path)
            if not resolved_model_path.is_file():
                raise FileNotFoundError(
                    f"Model file not found: {privacy_safe_path(resolved_model_path)}"
                )

            try:
                model = keras.models.load_model(resolved_model_path)
            except Exception as exc:
                raise RuntimeError(
                    "Could not load the model file. Verify that it is a trusted "
                    "and compatible Keras model."
                ) from exc

        self.model = model
        self.threshold = float(threshold)
        self.image_height, self.image_width, self.channels = self._model_input_shape()

    def inspect_image(self, image_path: str | Path) -> InspectionResult:
        report = self.inspect_path(image_path, batch_size=1)
        if report.errors:
            raise ValueError(report.errors[0]["error"])
        return report.results[0]

    def inspect_path(
        self,
        input_path: str | Path,
        recursive: bool = False,
        batch_size: int = 32,
    ) -> InspectionReport:
        source = Path(input_path)
        paths = self.collect_image_paths(source, recursive=recursive)
        display_root = source if source.is_dir() else source.parent
        return self.inspect_paths(
            paths,
            batch_size=batch_size,
            display_root=display_root,
        )

    def inspect_paths(
        self,
        image_paths: Iterable[str | Path],
        batch_size: int = 32,
        display_root: str | Path | None = None,
    ) -> InspectionReport:
        if batch_size < 1:
            raise ValueError("Batch size must be at least 1.")

        prepared: list[tuple[Path, np.ndarray]] = []
        errors: list[dict[str, str]] = []

        for image_path in image_paths:
            path = Path(image_path)
            try:
                prepared.append(
                    (
                        path,
                        privacy_safe_path(path, display_root),
                        self._prepare_image(path),
                    )
                )
            except (FileNotFoundError, ValueError, OSError) as exc:
                errors.append(
                    {
                        "image_path": privacy_safe_path(path, display_root),
                        "error": str(exc),
                    }
                )

        results: list[InspectionResult] = []
        for start in range(0, len(prepared), batch_size):
            batch = prepared[start : start + batch_size]
            images = np.stack([item[2] for item in batch])
            predictions = np.asarray(
                self.model.predict(images, verbose=0),
                dtype=np.float64,
            ).reshape(-1)

            if len(predictions) != len(batch):
                raise RuntimeError(
                    "Model returned an unexpected number of predictions."
                )

            for (_, display_path, _), probability in zip(batch, predictions):
                results.append(self._build_result(display_path, float(probability)))

        return InspectionReport(results=results, errors=errors)

    @staticmethod
    def collect_image_paths(
        input_path: str | Path,
        recursive: bool = False,
    ) -> list[Path]:
        path = Path(input_path)
        if not path.exists():
            raise FileNotFoundError(
                f"Input path not found: {privacy_safe_path(path)}"
            )

        if path.is_file():
            if path.suffix.lower() not in SUPPORTED_IMAGE_EXTENSIONS:
                raise ValueError(f"Unsupported image type: {path.suffix or '<none>'}")
            return [path]

        iterator = path.rglob("*") if recursive else path.glob("*")
        image_paths = sorted(
            candidate
            for candidate in iterator
            if candidate.is_file()
            and candidate.suffix.lower() in SUPPORTED_IMAGE_EXTENSIONS
        )

        if not image_paths:
            scope = "recursively" if recursive else "in the selected directory"
            raise ValueError(f"No supported images found {scope}.")

        return image_paths

    def _model_input_shape(self) -> tuple[int, int, int]:
        input_shape = self.model.input_shape
        if isinstance(input_shape, list):
            if len(input_shape) != 1:
                raise ValueError("Only single-input image models are supported.")
            input_shape = input_shape[0]

        if len(input_shape) != 4:
            raise ValueError(f"Expected a 4D image input, received {input_shape}.")

        _, height, width, channels = input_shape
        if not height or not width or channels not in {1, 3}:
            raise ValueError(f"Unsupported model input shape: {input_shape}.")

        return int(height), int(width), int(channels)

    def _prepare_image(self, image_path: Path) -> np.ndarray:
        if not image_path.is_file():
            raise FileNotFoundError(f"Image file not found: {image_path}")

        image_mode = "L" if self.channels == 1 else "RGB"
        resampling = getattr(Image, "Resampling", Image).NEAREST

        try:
            with Image.open(image_path) as image:
                image = image.convert(image_mode)
                image = image.resize(
                    (self.image_width, self.image_height),
                    resampling,
                )
                image_array = np.asarray(image, dtype=np.float32)
        except UnidentifiedImageError as exc:
            raise ValueError(f"Invalid image file: {image_path}") from exc

        if self.channels == 1:
            image_array = np.expand_dims(image_array, axis=-1)

        return image_array / 255.0

    def _build_result(
        self,
        image_path: str,
        probability_defective: float,
    ) -> InspectionResult:
        probability_defective = float(np.clip(probability_defective, 0.0, 1.0))
        probability_ok = 1.0 - probability_defective
        is_defective = probability_defective >= self.threshold
        label = "Defective" if is_defective else "OK"
        confidence = probability_defective if is_defective else probability_ok

        return InspectionResult(
            image_path=image_path,
            label=label,
            confidence=confidence,
            probability_ok=probability_ok,
            probability_defective=probability_defective,
            threshold=self.threshold,
        )
