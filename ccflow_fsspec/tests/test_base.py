import fsspec
import pytest
from ccflow import BaseModel, ModelRegistry
from pydantic import ValidationError

from ccflow_fsspec import FileSystemModel, FileSystemPath


class Output(BaseModel):
    location: FileSystemPath


@pytest.fixture
def registry():
    root = ModelRegistry.root()
    root.clear()
    yield root
    root.clear()


def test_url_string():
    output = Output(location="memory://profiles/run")
    assert output.location.filesystem is None
    assert output.location.url == "memory:///profiles/run"
    assert output.location.fs is fsspec.filesystem("memory")


def test_registry_filesystem_and_path(registry):
    registry.add("memory", FileSystemModel(protocol="memory"))
    output = Output(location={"filesystem": "/memory", "path": "profiles/run"})
    assert output.location.filesystem is registry["memory"]
    assert output.location.url == "memory:///profiles/run"


def test_registry_path(registry):
    registry.add("profiles", FileSystemPath(path="memory://profiles"))
    assert Output(location="/profiles").location is registry["profiles"]
    with pytest.raises(ValidationError):
        Output(location="/missing")


def test_join_and_write():
    location = Output(location="memory://written").location / "a" / "report.txt"
    location.fs.pipe_file(location.fs_path, b"data")
    assert location.url == "memory:///written/a/report.txt"
    assert fsspec.filesystem("memory").cat_file("/written/a/report.txt") == b"data"


def test_storage_options_hidden_from_repr():
    filesystem = FileSystemModel(protocol="memory", storage_options={"secret": "hunter2"})
    path = FileSystemPath(filesystem=filesystem, path="x")
    assert "hunter2" not in repr(filesystem)
    assert "hunter2" not in str(path)
    assert FileSystemModel.model_validate(filesystem.model_dump()).storage_options == {"secret": "hunter2"}


def test_round_trip():
    path = FileSystemPath(filesystem=FileSystemModel(protocol="memory", storage_options={"a": 1}), path="x/y")
    assert FileSystemPath.model_validate(path.model_dump()) == path
    assert FileSystemPath.model_validate_json(path.model_dump_json()) == path
