# TQ01 v0.1.0 — Quellinventar

> **SBC-03-Redaktionsfassung.** Quellen- und Belegdigestwerte in der historischen Darstellung bezeichnen die jeweiligen Originalfassungen. Die Positivliste und das SBC-03-Inventar binden die Veröffentlichungsbytes; es wurde nichts nachqualifiziert.

Quellen sind referenziert, keine historischen oder privaten Artefakte
kopiert. Die Commit-Inventare wurden gegen die Blobs des jeweiligen
Commits verifiziert, nicht gegen gleichnamige Arbeitsdateien.

| Quelle | Lokal gebundener SHA-256 |
|---|---|
| SBC-01 `research/ECA-01-EXP-01-SBC-01-Source-Inventory-v0.1.0.sha256` | `ab697765825f907d00791f5a16594664e9f176974bbc7583fb62b8f9a0764f09` |
| SBC-02 `research/ECA-01-EXP-01-SBC-02-Source-Inventory-v0.1.0.sha256` | `40024015c56ced782ab0b4499de0c19a93b5dfdea17f4d191a291010914d1bcf` |
| [K3-A v0.1.1](../../ECA-01-EXP-G02-F07-K3-A-Component-Qualification-Plan-v0.1.1.md) | `8bffe6fe0d0ac69c67898c3aba51435fa4a0b070b54a30abf32dbd573ff65da0` |
| [K3-A v0.1.2](../../ECA-01-EXP-G02-F07-K3-A-Component-Qualification-Plan-v0.1.2.md) | `fb0ac5c13e01edc581e54e743e0ce823999852cb8c17bd6ce7ef00a075b6be90` |
| [K3-A v0.1.3](../../ECA-01-EXP-G02-F07-K3-A-Independent-Supervisory-Process-and-Resource-Profile-Review-v0.1.3.md) | `3af14aeceaea53eb981119f22b57b46a555be4fa807f51e3b179c1c7a604f58e` |
| [K3-A v0.1.4](../../ECA-01-EXP-G02-F07-K3-A-Supervisory-Trust-Boundary-and-Failure-Closure-Specification-v0.1.4.md) | `9bb303b3d0eb18008262f7f00568fd71910b5e22e1d64114027dec7b9d052dfa` |
| [k3a/README.md](../k3a/README.md) | `5f596e6224c6faead7e60857523e75c325f3446761be599d93cc0d83de664c31` |
| Historisches K3-A-Manifest, identisch zu `SHA256SUMS.original`; [öffentliche Quellfassung](../k3a/SHA256SUMS) mit eigener Bytebindung | `f92184e700710db05ba32eaa85da9124eda43f5a543670d65c406ed937eb4540` |
| Original `SHA256SUMS.bound` | `875fd8be90052bed68155e9f1e95de44d5e8ae6c7c12ab9c592f0c60e95e2847` |
| Original `SHA256SUMS.build-directories` | `0f97abece3c6648a01b69a6902de59823af520346c89d76efdcfc27e19e9ad03` |
| v0.1.0-Entwurf aus Downloads (historische Referenz, nicht genehmigt) | `dba3927743c076fbdd78519a56c6b553db7296b1747b3388a8ceea2b1c370782` |
| `k3a-worker`: Arbeitsbestand = Original = gesicherter Rebuild | `dc87d29b712abeeb3b8a2db132323204c5fc93087cf5b1017ca27ad88518c108` |
| `k3a-coordinator`: Arbeitsbestand = Original = gesicherter Rebuild | `59167ef6e0c3a901eda3c0ca3f504fbeaf5d7025b003d3b91bb1925c97482f7a` |
| `libk3a-observer.a`: Arbeitsbestand = Original = gesicherter Rebuild | `41a461aea2377e6df28014cb903801540aac7fcb8e26d0714e1459918b3b906d` |
| Installiertes `/usr/lib/systemd/systemd` (keine aktive Bytebindung) | `799fd89964a716fb5f26c4506047190b6e842ac2745b473bd45351c4d8cbd929` |
| Installiertes `/usr/lib/systemd/systemd-executor` | `7444817ff087099a021e7c4eabefc0f894f48028513a78c207da03572329e136` |

Historischer Originalpfad verbleibt privat.
Historische Prüfsummen binden die drei F07-Herkunftsdokumente aus
SBC-02, Quellen, Tests, Linkereingaben und Lieferartefakte.

Systemquellen (lokal): `/etc/os-release`, `/etc/debian_version`,
`uname`, `dpkg-query`, `/boot/config-6.12.122+deb13-amd64`,
`/usr/include/linux/sched.h`, x86-64-Syscall-Header, `/proc`,
`/sys/fs/cgroup`, `/sys/power`, `findmnt`/`df`/`stat`, lesende
systemd-/login1- und D-Bus-Abfragen, installierte
`org.freedesktop.systemd1.policy`. Dokumentation: manpages 6.9.1-1,
systemd 257.13-1~deb13u1; `systemd.service`, `systemd.kill`,
`systemd.exec`, `systemd.resource-control`, `systemd.unit`,
`systemd.slice`, `systemd.timer`, `org.freedesktop.systemd1`,
`org.freedesktop.login1`, `systemd-inhibit`, `cgroups`, `clone`,
`pidfd_open`, `waitid`, `timerfd_create`, `proc_pid_stat`,
`proc_pid_status`, `fsync`. Keine Ableitung operativ wirksamer
Genehmigung aus installierten Manpages, Policy-Dateien oder Headern.
