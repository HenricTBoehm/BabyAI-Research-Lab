"""PRQ-07 target-host preflight, read-only on a sacrificial qualification store.

Two real OS principals run their respective checks; separate reviewer validates
the handoff. This preflight is never an operational approval or a pilot start.
"""
import argparse
from contextlib import closing
import errno
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import stat
import sys

from .eca01.journal import digest
from .eca01_custody import WitnessClient, require

SCHEMA="eca01-prq07-preflight-v1"
FILES=("eca01_custody.py","eca01_hardened.py","eca01_seed_namespace.py","eca01_custody_preflight.py")


def _metadata(path):
    p=Path(path)
    st=p.lstat()
    return {"uid":st.st_uid,"mode":stat.S_IMODE(st.st_mode),"links":st.st_nlink,
            "regular":stat.S_ISREG(st.st_mode),"directory":stat.S_ISDIR(st.st_mode),
            "socket":stat.S_ISSOCK(st.st_mode),"symlink":stat.S_ISLNK(st.st_mode)}


def _safe_owner(info,uid,*,kind):
    return info[kind] and not info["symlink"] and info["uid"] in (0,uid) and not(info["mode"]&0o022)


def _paths_protected(path,uid):
    # Conservative rule: no writable group/world ancestor, including sticky dirs.
    return all(_safe_owner(_metadata(p),uid,kind="directory") for p in Path(path).parents)


def custodian_report(store,socket_path,operator_uid):
    """Run as the actual custodian on an existing, dedicated test witness."""
    uid=os.geteuid()
    store,socket_path=Path(store).absolute(),Path(socket_path).absolute()
    code=Path(__file__).absolute().parent
    report={"schema":SCHEMA,"custodian_uid":uid,"operator_uid":operator_uid,
            "store":str(store),"socket":str(socket_path),"code_root":str(code),
            "store_id":None,"checks":{},"sources":{},"errors":[],
            "interpreter":sys.executable,"python_version":sys.version.split()[0]}
    checks=report["checks"]
    checks["distinct_nonroot_roles"]=uid!=0 and operator_uid>0 and uid!=operator_uid
    try:
        db,parent,sock=(_metadata(p) for p in (store,store.parent,socket_path))
        checks["private_store"]=db["regular"] and db["links"]==1 and db["uid"]==uid and db["mode"]&0o077==0
        checks["private_store_directory"]=parent["directory"] and parent["uid"]==uid and parent["mode"]&0o077==0
        checks["protected_store_ancestors"]=_paths_protected(store,uid)
        checks["custodian_socket"]=sock["socket"] and sock["uid"]==uid
        checks["protected_socket_ancestors"]=_paths_protected(socket_path,uid)
        with closing(sqlite3.connect(store.as_uri()+"?mode=ro",uri=True)) as conn:
            rows=conn.execute("SELECT id FROM identity").fetchall()
        require(len(rows)==1 and isinstance(rows[0][0],str),"Invalid store identity")
        report["store_id"]=rows[0][0]
        checks["existing_store_identity"]=True
    except Exception as exc:
        report["errors"].append(type(exc).__name__+": "+str(exc))
    try:
        checks["protected_code_ancestors"]=_paths_protected(code/"eca01_custody.py",uid)
        safe=True
        for p in sorted(code.rglob("*.py")):
            name=str(p.relative_to(code))
            info=_metadata(p)
            safe=safe and _safe_owner(info,uid,kind="regular") and info["links"]==1 and _paths_protected(p,uid)
            report["sources"][name]=hashlib.sha256(p.read_bytes()).hexdigest()
        safe=safe and set(FILES)<=set(report["sources"])
        checks["protected_code_files"]=safe
    except Exception as exc:
        report["errors"].append(type(exc).__name__+": "+str(exc))
    required=("distinct_nonroot_roles","private_store","private_store_directory","protected_store_ancestors",
              "custodian_socket","protected_socket_ancestors","existing_store_identity",
              "protected_code_ancestors","protected_code_files")
    report["precheck_pass"]=all(checks.get(k) is True for k in required) and not report["errors"]
    return {"attestation":report,"sha256":digest(report)}


def open_denied(path,flags):
    """Attempt open only, no write, truncate, create, chmod or unlink."""
    try:
        fd=os.open(path,flags|os.O_NOFOLLOW)
    except OSError as exc:
        return exc.errno in (errno.EACCES,errno.EPERM)
    else:
        os.close(fd)
        return False


def _operator_can_replace(path):
    # Writable/searchable parent permits replacing its entry; conservatively
    # treat any writable/searchable ancestor as a failure even if sticky.
    return any(os.access(p,os.W_OK|os.X_OK,effective_ids=True) for p in Path(path).parents)


def operator_report(envelope,pinned_sha256,stream):
    """Run as experiment operator; pinned digest handed over out of band."""
    report={"schema":SCHEMA,"operator_uid":os.geteuid(),"attestation_sha256":pinned_sha256,
            "checks":{},"errors":[],"witness_head":None}
    a=envelope["attestation"]
    require(envelope["sha256"]==digest(a)==pinned_sha256,"Custodian attestation digest mismatch")
    require(a["schema"]==SCHEMA,"Unknown attestation schema")
    checks=report["checks"]
    checks["custodian_precheck"]=a["precheck_pass"] is True
    checks["distinct_nonroot_roles"]=os.geteuid()==a["operator_uid"] and os.geteuid()!=0 and os.geteuid()!=a["custodian_uid"]
    # Do not probe a real store if the necessary role separation is absent.
    if checks["custodian_precheck"] and checks["distinct_nonroot_roles"]:
        try:
            checks["store_read_denied"]=open_denied(a["store"],os.O_RDONLY)
            checks["store_write_open_denied"]=open_denied(a["store"],os.O_WRONLY)
            checks["store_ancestors_not_replaceable"]=not _operator_can_replace(a["store"])
            checks["socket_ancestors_not_replaceable"]=not _operator_can_replace(a["socket"])
            names=a["sources"]
            require(set(FILES)<=set(names) and all(not Path(n).is_absolute() and ".." not in Path(n).parts for n in names),
                    "Incomplete or unsafe code inventory")
            source_paths=[Path(a["code_root"])/name for name in names]
            checks["custodian_code_not_writable"]=all(not os.access(p,os.W_OK,effective_ids=True)
                                                      and not _operator_can_replace(p) for p in source_paths)
            # Authenticates actual server UID via SO_PEERCRED and pinned store ID.
            # head is read-only, even for an as-yet unenrolled qualification stream.
            client=WitnessClient(a["socket"],a["store_id"],a["custodian_uid"])
            report["witness_head"]=client.head(stream)
            checks["peer_uid_and_store_pinned"]=True
        except Exception as exc:
            report["errors"].append(type(exc).__name__+": "+str(exc))
    required=("custodian_precheck","distinct_nonroot_roles","store_read_denied","store_write_open_denied",
              "store_ancestors_not_replaceable","socket_ancestors_not_replaceable",
              "custodian_code_not_writable","peer_uid_and_store_pinned")
    report["precheck_pass"]=all(checks.get(k) is True for k in required) and not report["errors"]
    report["disposition"]="PRECHECK-PASS; PRQ-07 HOLD" if report["precheck_pass"] else "HOLD"
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest="command",required=True)
    p=sub.add_parser("custodian")
    p.add_argument("--store",required=True,type=Path)
    p.add_argument("--socket",required=True,type=Path)
    p.add_argument("--operator-uid",required=True,type=int)
    p=sub.add_parser("operator")
    p.add_argument("--attestation",required=True,type=Path)
    p.add_argument("--pinned-sha256",required=True)
    p.add_argument("--qualification-stream",required=True)
    args=parser.parse_args()
    if args.command=="custodian":
        report=custodian_report(args.store,args.socket,args.operator_uid)
    else:
        report=operator_report(json.loads(args.attestation.read_text()),args.pinned_sha256,args.qualification_stream)
    print(json.dumps(report,indent=2,allow_nan=False))


if __name__=="__main__":
    main()
