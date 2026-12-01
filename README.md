# ccflow-fsspec

ccflow models for fsspec filesystems and paths

[![Build Status](https://github.com/1kbgz/ccflow-fsspec/actions/workflows/build.yaml/badge.svg?branch=main&event=push)](https://github.com/1kbgz/ccflow-fsspec/actions/workflows/build.yaml)
[![codecov](https://codecov.io/gh/1kbgz/ccflow-fsspec/branch/main/graph/badge.svg)](https://codecov.io/gh/1kbgz/ccflow-fsspec)
[![License](https://img.shields.io/github/license/1kbgz/ccflow-fsspec)](https://github.com/1kbgz/ccflow-fsspec)
[![PyPI](https://img.shields.io/pypi/v/ccflow-fsspec.svg)](https://pypi.python.org/pypi/ccflow-fsspec)

## Overview

`ccflow-fsspec` lets ccflow models take fsspec locations. `FileSystemModel` holds a
protocol and its storage options, so a backend and its credentials can be registered
once. `FileSystemPath` is a path on a filesystem, for any model field that reads or
writes files.

A `FileSystemPath` field accepts a URL, a registered filesystem with a path, or a
registered path:

```yaml
filesystems:
  archive:
    _target_: ccflow_fsspec.FileSystemModel
    protocol: s3
    storage_options:
      endpoint_url: https://s3.example.com
      key: ${oc.env:ARCHIVE_KEY}
      secret: ${oc.env:ARCHIVE_SECRET}

job:
  scratch: memory://scratch
  output:
    filesystem: /filesystems/archive
    path: bucket/reports
```

A string is read as a URL only when it contains `://`; any other string is a registry
reference, so local paths are written as `file:///path`. A URL without a registered
filesystem uses no storage options. Validation does not touch the backend.

```python
report = job.output / "2026-12-01.html"
report.fs.pipe_file(report.fs_path, html.encode())
print(report.url)  # s3://bucket/reports/2026-12-01.html
```

`storage_options` is left out of model reprs, but it is part of the model's
serialized form, which ccflow uses to send models to other processes.

> [!NOTE]
> This library was generated using [copier](https://copier.readthedocs.io/en/stable/) from the [Base Python Project Template repository](https://github.com/python-project-templates/base).
