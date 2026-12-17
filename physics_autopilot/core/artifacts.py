"""Immutable content-addressed artifacts, scoped to a trusted control-plane job.
Linux dirfd/no-follow access; no user-supplied paths. Workers do not mount this
store. The root must be a private directory owned by the control service.
"""
from __future__ import annotations
import os
import stat
import secrets
from pathlib import Path
from .contracts import require, ident, integer, digest, sha256

MAX_BYTES=128*1024*1024
DIR_FLAGS=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW
READ_FLAGS=os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK

class JobArtifacts:
    def __init__(self,root:Path,job_id:str,revision:int):
        require(isinstance(root,Path) and root.is_absolute(),"absolute trusted root required")
        ident(job_id)
        integer(1,1_000_000)(revision)
        self.root=root
        self.scope=sha256((job_id+":"+str(revision)).encode("ascii"))

    @staticmethod
    def _private(fd):
        st=os.fstat(fd)
        require(stat.S_ISDIR(st.st_mode) and st.st_uid==os.geteuid()
                and st.st_mode & 0o077==0,"artifact directory must be private")

    def _open(self):
        root=os.open(self.root,DIR_FLAGS)
        try:
            self._private(root)
            try:
                os.mkdir(self.scope,0o700,dir_fd=root)
                os.fsync(root)
            except FileExistsError:
                pass
            child=os.open(self.scope,DIR_FLAGS,dir_fd=root)
            try:
                self._private(child)
                return child
            except BaseException:
                os.close(child)
                raise
        finally:
            os.close(root)

    @staticmethod
    def _read(fd,key):
        f=os.open(key,READ_FLAGS,dir_fd=fd)
        try:
            st=os.fstat(f)
            require(stat.S_ISREG(st.st_mode) and st.st_uid==os.geteuid()
                    and st.st_mode & 0o077==0 and 0<st.st_size<=MAX_BYTES,
                    "invalid artifact file")
            with os.fdopen(f,"rb",closefd=False) as reader:
                data=reader.read(MAX_BYTES+1)
            require(len(data)==st.st_size and sha256(data)==key,"artifact integrity mismatch")
            return data
        finally:
            os.close(f)

    def get(self,key):
        digest(key)
        fd=self._open()
        try:
            return self._read(fd,key)
        finally:
            os.close(fd)

    def put(self,data):
        require(type(data) is bytes and 0<len(data)<=MAX_BYTES,"invalid artifact bytes")
        key=sha256(data)
        fd=self._open()
        tmp=".tmp-"+secrets.token_hex(16)
        created=False
        try:
            try:
                self._read(fd,key)
                return key
            except FileNotFoundError:
                pass
            f=os.open(tmp,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=fd)
            created=True
            with os.fdopen(f,"wb") as writer:
                writer.write(data)
                writer.flush()
                os.fsync(writer.fileno())
            try:
                os.link(tmp,key,src_dir_fd=fd,dst_dir_fd=fd,follow_symlinks=False)
            except FileExistsError:
                pass
            require(self._read(fd,key)==data,"conflicting artifact")
            os.unlink(tmp,dir_fd=fd)
            created=False
            os.fsync(fd)
            return key
        finally:
            if created:
                os.unlink(tmp,dir_fd=fd)
                os.fsync(fd)
            os.close(fd)
