"""Synthetic parser and adapter checks; no learner or network."""
import hashlib
import io
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch, Mock
import isolate_learner_r01 as i

NAME="_json.cpython-312-x86_64-linux-gnu.so"
BASE_TAGS=[(5,0x200),(6,0x220),(10,16),(11,24),(0,0)]
def elf(tags=None,kind=3,extra_interp=False):
    data=bytearray(0x300)
    ident=b"\x7fELF\x02\x01\x01"+b"\x00"*9
    tags=BASE_TAGS if tags is None else tags
    struct.pack_into("<16sHHIQQQIHHHHHH",data,0,ident,kind,62,1,0,64,0,0,64,56,3 if extra_interp else 2,0,0,0)
    struct.pack_into("<IIQQQQQQ",data,64,1,5,0,0,0,len(data),len(data),0x1000)
    struct.pack_into("<IIQQQQQQ",data,120,2,6,0x100,0x100,0,16*len(tags),16*len(tags),8)
    if extra_interp:
        struct.pack_into("<IIQQQQQQ",data,176,3,4,0x250,0x250,0,8,8,1)
    for n,(tag,val) in enumerate(tags):
        struct.pack_into("<qQ",data,0x100+16*n,tag,val)
    return bytes(data)

class ELFTests(unittest.TestCase):
    def test_dependency_free_elf(self):
        self.assertTrue(i.verify_no_external_dynamic_dependencies(elf()))

    def test_needed_or_redirect_tags_denied(self):
        for tag in (1,15,29,0x6ffffefa,0x6ffffefb,0x6ffffefc,0x6ffffffe,0x7ffffffd,0x7fffffff):
            with self.subTest(tag=hex(tag)),self.assertRaises(i.Hold):
                i.verify_no_external_dynamic_dependencies(elf([(tag,1)]+BASE_TAGS))

    def test_malformed_headers_denied(self):
        for raw in (b"not ELF",elf(kind=2),elf(extra_interp=True),elf()[:100]):
            with self.subTest(size=len(raw)),self.assertRaises(i.Hold):
                i.verify_no_external_dynamic_dependencies(raw)

    def test_missing_and_duplicate_null_metadata_denied(self):
        for tags in (BASE_TAGS[:-1],BASE_TAGS[1:],[(5,0x200)]+BASE_TAGS,
                     BASE_TAGS+[(5,0x200)],BASE_TAGS[:-1]+[(0,1)]):
            with self.subTest(tags=tags),self.assertRaises(i.Hold):
                i.verify_no_external_dynamic_dependencies(elf(tags))

    def test_invalid_load_mapping_denied(self):
        raw=bytearray(elf())
        # PT_DYNAMIC vaddr no longer corresponds to file mapping.
        struct.pack_into("<Q",raw,120+16,0x400)
        with self.assertRaises(i.Hold):
            i.verify_no_external_dynamic_dependencies(bytes(raw))

    def test_symbol_metadata_mapping_denied(self):
        with self.assertRaises(i.Hold):
            i.verify_no_external_dynamic_dependencies(elf([(5,0x10000)]+BASE_TAGS[1:]))

class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        base=Path(self.temp.name)
        self.root=base/"root"
        dest=self.root/"runtime/lib/python3.12/lib-dynload"
        dest.mkdir(parents=True)
        self.source=base/NAME
        self.source.write_bytes(elf())
        self.staged=dest/NAME
        self.staged.write_bytes(elf())
        self.r=Mock(LDD="/usr/bin/ldd",CLEAN={"LC_ALL":"C"})
        self.a=i.StageRuntime(self.r)

    def result(self,stdout="\tstatically linked\n",code=0,stderr=""):
        return subprocess.CompletedProcess([],code,stdout,stderr)

    def test_exact_static_report_verified_for_both_names(self):
        for name in sorted(i.STATIC_NAMES):
            source=self.source.with_name(name)
            source.write_bytes(elf())
            (self.staged.parent/name).write_bytes(elf())
            with patch.object(i.subprocess,"run",return_value=self.result()):
                self.a.dependencies(source,self.root)
        self.assertEqual(len(self.a.accepted),2)
        self.assertEqual({name for name,sha in self.a.accepted},i.STATIC_NAMES)
        self.r.dependencies.assert_not_called()

    def test_needed_elf_rejects_even_static_ldd_claim(self):
        raw=elf([(1,1)]+BASE_TAGS)
        self.source.write_bytes(raw);self.staged.write_bytes(raw)
        with patch.object(i.subprocess,"run",return_value=self.result()),self.assertRaises(i.Hold):
            self.a.dependencies(self.source,self.root)
        self.assertFalse(self.a.accepted)

    def test_stage_bytes_must_match_source(self):
        self.staged.write_bytes(b"synthetic mismatch")
        with patch.object(i.subprocess,"run",return_value=self.result()),self.assertRaises(i.Hold):
            self.a.dependencies(self.source,self.root)

    def test_stderr_nonzero_empty_or_ambiguous_reports_rejected(self):
        for result in (self.result(code=1), self.result(stderr="warning"),
                       self.result(stdout=""),self.result(stdout="statically linked\n libfoo => not found\n")):
            with self.subTest(result=result),patch.object(i.subprocess,"run",return_value=result),self.assertRaises(i.Hold):
                self.a.dependencies(self.source,self.root)
        self.r.dependencies.assert_not_called()

    def test_normal_dynamic_report_delegates_original_resolver(self):
        with patch.object(i.subprocess,"run",return_value=self.result("libc.so.6 => /lib/libc.so.6 (0x1234)\n")):
            self.a.dependencies(self.source,self.root)
        self.r.dependencies.assert_called_once_with(self.source,self.root)
        self.assertFalse(self.a.accepted)

    def test_other_names_never_receive_exception(self):
        other=self.source.with_name("math.cpython-312-x86_64-linux-gnu.so")
        self.r.dependencies.side_effect=i.Hold("original resolver denial")
        with patch.object(i.subprocess,"run") as run,self.assertRaises(i.Hold):
            self.a.dependencies(other,self.root)
        run.assert_not_called()
        self.r.dependencies.assert_called_once_with(other,self.root)

class ContractTests(unittest.TestCase):
    def test_prior_source_pins(self):
        self.assertEqual(len(i.pinned_sources()),2)

    def test_forged_release_denied(self):
        cb=Mock()
        with self.assertRaises(i.Hold):
            i.launch(authorized=True,callback=cb)
        cb.assert_not_called()

    def test_only_exact_development_cli(self):
        for args in ([],["--pilot"],["--verify-development-only","extra"]):
            with self.subTest(args=args),patch.object(i.sys,"argv",["isolate_learner_r01.py",*args]),patch.object(i,"verify") as verify,patch("sys.stderr",new=io.StringIO()):
                self.assertEqual(i.main(),2)
                verify.assert_not_called()

    def test_no_retry_after_error(self):
        with patch.object(i.sys,"argv",["isolate_learner_r01.py","--verify-development-only"]),patch.object(i,"verify",side_effect=i.Hold("synthetic")) as verify,patch("sys.stderr",new=io.StringIO()):
            self.assertEqual(i.main(),2)
            verify.assert_called_once_with()

if __name__=="__main__":
    unittest.main()
