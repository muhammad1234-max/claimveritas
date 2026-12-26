# Integrity of the sealed files

> The answer key was written by an AI and no lawyer has checked it. The evidence roles of this audit were made by an AI as well. All rates show agreement with the key and not legal correctness. Ranges are 95% intervals.

**All checks passed.**

- 48 original files match every manifest that covers them, before and after the audit.
- 606 files of the frozen search copy match the freeze. The configuration is `67a7efd076d70437` and the commit is `4c8e19b1`.
- 14 corpus tables had the frozen content when the audit began: 459 instruments, 40,964 provisions and 40,412 chunks.
- Both prediction sets hold 150 different questions with places 1 to 20 and no repeated provision.
- The run log shows one process, no interruption and no second run.

## Limits

- 16 files were sealed before the scores existed, among them the predictions, the traces, the key and the protocol. 30 files were hashed only at the end of the phase. Their hashes prove no change after that time and nothing about the time before.
- Two files have no original hash: the run pointer and the list of checksums itself.
- File times come from one computer and could be changed. They agree with the session record.
