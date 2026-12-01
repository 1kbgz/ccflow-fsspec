from typing import Any

import fsspec
from ccflow import BaseModel
from fsspec import AbstractFileSystem
from fsspec.core import url_to_fs
from pydantic import Field, model_validator

__all__ = ("FileSystemModel", "FileSystemPath")


class FileSystemModel(BaseModel):
    """An fsspec filesystem: a protocol and the storage options, including any credentials, used to open it.

    Register one to configure a backend once and refer to it from many paths.
    """

    protocol: str = Field(default="file", description="fsspec protocol, such as file, memory, or s3.")
    storage_options: dict[str, Any] = Field(default_factory=dict, repr=False, description="Keyword arguments for the filesystem.")

    @property
    def fs(self) -> AbstractFileSystem:
        # fsspec caches instances by protocol and options, so repeated calls return the same filesystem.
        return fsspec.filesystem(self.protocol, **self.storage_options)


class FileSystemPath(BaseModel):
    """A path on an fsspec filesystem.

    Validates from a URL string such as ``s3://bucket/prefix`` (a string must contain ``://``; other strings are
    registry references), from a mapping with a ``filesystem`` (a ``FileSystemModel`` or a registry reference to one)
    and a ``path``, or from a registry reference to a registered ``FileSystemPath``. Without a ``filesystem``, the
    filesystem comes from the protocol in ``path``, with no storage options. Nothing is checked against the backend.
    """

    filesystem: FileSystemModel | None = Field(default=None, description="Filesystem holding the path; inferred from the URL when not set.")
    path: str = Field(description="Path on the filesystem, or a URL.")

    @model_validator(mode="wrap")
    @classmethod
    def _validate_url(cls, value: Any, handler: Any) -> "FileSystemPath":
        if isinstance(value, str) and "://" in value:
            value = {"path": value}
        return handler(value)

    @property
    def fs(self) -> AbstractFileSystem:
        return self.filesystem.fs if self.filesystem is not None else url_to_fs(self.path)[0]

    @property
    def fs_path(self) -> str:
        """The path as the filesystem's methods take it, without a protocol."""
        return self.fs._strip_protocol(self.path)

    @property
    def url(self) -> str:
        return self.fs.unstrip_protocol(self.fs_path)

    def __truediv__(self, other: str) -> "FileSystemPath":
        return self.model_copy(update={"path": f"{self.path.rstrip('/')}/{other.lstrip('/')}"})
