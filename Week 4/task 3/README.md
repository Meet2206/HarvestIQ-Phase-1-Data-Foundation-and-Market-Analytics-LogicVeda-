# Week 4 — Task 3: v1.0.0 release and rebuild

This task packages the project for a reproducible clean-machine check. The
Docker image and GitHub Actions workflow run a non-sensitive smoke test using
a temporary fixture; the supplied client source files are not copied into the
release package or committed by this task.

## Local commands

```bash
python3 "Week 4/task 3/smoke_test.py"
docker build -f "Week 4/task 3/Dockerfile" -t harvestiq:v1.0.0 .
```

The release note is in [`release_note.md`](release_note.md). The project
design is in [`../../design.md`](../../design.md).
