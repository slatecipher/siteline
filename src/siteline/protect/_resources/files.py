"""Device asset files, such as a doorbell's animations."""

from typing import Annotated, Literal

from clientx import AsyncResource, File, Resource, method

from siteline.protect.models import FileSchema

type _FileType = Literal["animations"]


class Files(Resource, prefix="/files/{file_type}", tags=["files"]):
    """Device asset files, such as a doorbell's animations."""

    # Not a tool: a model can't send a file. The spec doesn't name the form's
    # field: `file` is the usual one, not yet seen on a live console.
    @method.post(include_in_tools=False)
    def upload(
        self,
        file_type: _FileType,
        file: Annotated[bytes | tuple[str, bytes, str], File()],
    ) -> FileSchema:
        """Upload an asset file, such as an animation for a doorbell's screen.

        Args:
            file_type: The kind of asset.
            file: The file's content, or a `(name, content, content_type)`
                tuple. A GIF, JPEG or PNG image, or MP3, MP4, WAV or CAF
                audio.
        """
        ...

    @method.get()
    def list(self, file_type: _FileType) -> list[FileSchema]:
        """List the asset files of a kind, such as a doorbell's animations.

        These are files uploaded for devices to use, not recordings or
        snapshots. Each has its name, its original file name and its path, not
        its contents.

        Args:
            file_type: The kind of asset: `animations`, the only one so far.
        """
        ...


class AsyncFiles(AsyncResource, prefix="/files/{file_type}", tags=["files"]):
    """Device asset files, such as a doorbell's animations."""

    # Not a tool: a model can't send a file. The spec doesn't name the form's
    # field: `file` is the usual one, not yet seen on a live console.
    @method.post(include_in_tools=False)
    async def upload(
        self,
        file_type: _FileType,
        file: Annotated[bytes | tuple[str, bytes, str], File()],
    ) -> FileSchema:
        """Upload an asset file, such as an animation for a doorbell's screen.

        Args:
            file_type: The kind of asset.
            file: The file's content, or a `(name, content, content_type)`
                tuple. A GIF, JPEG or PNG image, or MP3, MP4, WAV or CAF
                audio.
        """
        ...

    @method.get()
    async def list(self, file_type: _FileType) -> list[FileSchema]:
        """List the asset files of a kind, such as a doorbell's animations.

        These are files uploaded for devices to use, not recordings or
        snapshots. Each has its name, its original file name and its path, not
        its contents.

        Args:
            file_type: The kind of asset: `animations`, the only one so far.
        """
        ...
