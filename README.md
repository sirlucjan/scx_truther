<h1 align="center">
  <img src="docs/logo.png" alt="scx_truther" width="340">
</h1>

<p align="center">
  <strong>One global FIFO. Infinite cosmic certainty.</strong>
</p>

<p align="center">
  A useless sched_ext scheduler written in Rust BPF.<br>
  A demo, a joke, and a cry for help.
</p>

> [!WARNING]
> **scx_truther is NOT a serious scheduler.**
> It does not optimize performance and is not suitable for production use.
> While attached, it really is your system's sched_ext scheduler.
> The stars will not save your latency.

## What does it do?

Nothing useful. It does, however, schedule tasks.

The kernel-side policy is deliberately minimal: a waking task prefers an
idle CPU within its LLC, falling back to its previous CPU. Tasks enqueued
by the scheduler go into a single global FIFO dispatch queue with the
default time slice. No vtime, no per-task state, no cosmic scheduling
heuristics.

Meanwhile, a userspace oracle delivers a full reading at startup and
another piece of questionable wisdom every 13 seconds. The oracle does
not influence scheduling decisions. Mercury is not a tunable.

The project serves as a demonstration of [`scx_rustsched`](https://github.com/sched-ext/scx),
a teaching tool for sched_ext, and a deliberately non-competitive example
of a scheduler whose BPF program is written in Rust.

## Requirements

- Rust 1.91 or newer (the crate's MSRV).
- For the BPF build: `rust-src`, a `bpf-linker` built against the same LLVM
  as the Rust compiler, `llvm-objcopy`, and `llvm-nm`.
- To run: Linux 7.2 or newer with the sched_ext CID interface and BPF
  arenas, or an older kernel with the necessary interfaces backported.

Without the BPF toolchain, the build only warns and the resulting binary
refuses to start. A successful userspace build alone does not establish
that the scheduler can run.

## How to run

Build and load the scheduler:

```bash
cargo build --release --locked
sudo ./target/release/scx_truther
```

Press Ctrl-C to detach it and let the kernel's own scheduler take over
again. The oracle will deliver its final truth and go quiet.

To check the BPF object with the kernel verifier without attaching the
scheduler, use:

```bash
sudo ./target/release/scx_truther --verify
```

This is particularly useful after modifying `bpf/`: compiling a scheduler
is no guarantee that the verifier will accept it.

## Choose your truth

The full startup reading covers every category, regardless of `--mode`.
The selected mode controls only the periodic readings.

| Mode | Questionable service provided |
| --- | --- |
| `all` (default) | Random periodic truths, excluding PID numerology |
| `astrology` | Horoscopes and zodiac wisdom |
| `conspiracy` | Conspiracy theories |
| `numerology` | The scheduler PID's life path number |
| `mercury` | Mercury retrograde, the universal debugging excuse |
| `cryptid` | Cryptid sightings among running processes |
| `tarot` | Tarot readings |
| `runes` | Rune casts |
| `eightball` (or `8ball`) | Answers from a magic 8-ball |
| `omen` | Load averages interpreted as omens |
| `biorhythm` | The scheduler process's questionable biorhythms |

For example, to consult the tarot every 13 seconds:

```bash
sudo ./target/release/scx_truther --mode=tarot
```

Use `--help` to see the available options, including the shared
`scx_rustsched` loader options.

## Sample truths

```text
Horoscope: Trust no benchmark you did not run yourself.
Mercury is not retrograde. You have no excuse today.
Tarot draw: Strength
You will resist the urge to rewrite it in Rust. Eventually you will not.
```

## Design goals

- Be useless.
- Stay useless.
- Never accidentally become useful.
- Compile successfully.
- Keep all supernatural phenomena in userspace.

## Project layout

| Path | Content |
| --- | --- |
| [`bpf/src/main.rs`](bpf/src/main.rs) | The Rust BPF scheduler: a global FIFO policy in two callbacks |
| [`src/scheduler.rs`](src/scheduler.rs) | Loader integration, `--mode`, and oracle lifecycle |
| [`src/truth.rs`](src/truth.rs) and the rest of `src/` | The oracle and its sources of questionable wisdom |
| [`build.rs`](build.rs) | Builds `bpf/` into the objects embedded by the loader |
| [`tests/truth.rs`](tests/truth.rs) | Tests for deterministic readings, numerology, and mode parsing |

## Updating scx_rustsched

`Cargo.toml` and `bpf/Cargo.toml` pin all three `scx_rustsched` components
to the same revision of [sched-ext/scx](https://github.com/sched-ext/scx).
Update the `rev` values together, then refresh both lockfiles:

```bash
cargo update
(cd bpf && cargo update)
```

The BPF build runs with `--locked`, so keep `bpf/Cargo.lock` in sync.
Run the tests and verify the BPF object before trusting the new revision.
The oracle cannot predict ABI breakage.

## License

GPL-2.0-only. See [LICENSE](LICENSE). The BPF side has to be GPL for the
kernel to load it, and `scx_rustsched` is GPL-2.0-only.
