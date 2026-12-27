from pathlib import Path

import boto3
from botocore.exceptions import BotoCoreError, ClientError


class S3Archive:
    def __init__(
        self,
        bucket_name: str,
        region_name: str = "af-south-1",
        client=None,
    ):
        if not bucket_name.strip():
            raise ValueError("S3 bucket name cannot be empty")

        self.bucket_name = bucket_name
        self.client = client or boto3.client(
            "s3",
            region_name=region_name,
        )

    def upload_file(
        self,
        file_path: str | Path,
        object_key: str,
    ) -> str:
        path = Path(file_path)

        if not path.is_file():
            raise FileNotFoundError(path)

        if not object_key.strip() or object_key.startswith("/"):
            raise ValueError("Invalid S3 object key")

        try:
            self.client.upload_file(
                str(path),
                self.bucket_name,
                object_key,
            )
        except (BotoCoreError, ClientError) as exc:
            raise RuntimeError(
                f"S3 upload failed: {exc}"
            ) from exc

        return f"s3://{self.bucket_name}/{object_key}"

    def upload_directory(
        self,
        directory: str | Path,
        prefix: str,
    ) -> list[str]:
        root = Path(directory)

        if not root.is_dir():
            raise NotADirectoryError(root)

        uploaded = []

        for file_path in root.rglob("*"):
            if file_path.is_file():
                relative_path = file_path.relative_to(root).as_posix()
                key = f"{prefix.strip('/')}/{relative_path}".strip("/")
                uploaded.append(
                    self.upload_file(file_path, key)
                )

        return uploaded
