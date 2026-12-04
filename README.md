# scx_truther

⚠️ WARNING ⚠️

scx_truther is NOT a serious scheduler.
It does NOT optimize performance.
It is NOT suitable for production use.

This project exists purely as:
- a demonstration of scx_rustsched, the sched-ext framework for schedulers
  whose BPF program is written in Rust
- a teaching tool for sched-ext
- a non-competitive example scheduler

If you are looking for performance, you are in the wrong repository.

## What does it do?

Nothing useful.

It attaches as a sched-ext scheduler, puts every task in one global FIFO,
and tells you the truth: a full reading at startup, then one truth every
13 seconds.

While it runs it really is the system's scheduler. Ctrl-C detaches it and
the kernel's own scheduler takes over again.

## Goals

- Be useless.
- Stay useless.
- Never accidentally become useful.

## Design goals

- Maximum absurdity.
- Minimum practicality.
- Compile successfully.

## Layout

| Path | Content |
| --- | --- |
| `bpf/src/main.rs` | The scheduler: Rust compiled to BPF, a global FIFO in two callbacks |
| `src/scheduler.rs` | The loader's side: the `--mode` option and the readings |
| `src/truth.rs` and the rest of `src/` | The oracle |
| `build.rs` | Builds `bpf/` into the objects the loader embeds |

## Requirements

Building the BPF side needs Rust with `rust-src`, a `bpf-linker` built
against the same LLVM as the Rust compiler, `llvm-objcopy` and `llvm-nm`.
Without them the build only warns, and the binary refuses to start.

Running needs a kernel with the sched_ext cid interface and BPF arenas:
Linux 7.2 or newer, or an older kernel with the interface backported.

## How to run

```bash
cargo build --release
sudo ./target/release/scx_truther
```

`--mode=NAME` keeps the periodic readings to one flavor of nonsense: `all`
(the default), `astrology`, `conspiracy`, `numerology`, `mercury`,
`cryptid`, `tarot`, `runes`, `eightball`, `omen` or `biorhythm`.

`--verify` loads the BPF object and stops, which is the check to run after
changing `bpf/`: a scheduler that compiles can still be refused by the
verifier. `--help` lists the options every scx_rustsched loader takes.

## Updating scx_rustsched

`Cargo.toml` and `bpf/Cargo.toml` pin the same revision of
[sched-ext/scx](https://github.com/sched-ext/scx). Change the `rev` in
both, then run `cargo update` in the root and in `bpf/`: the BPF build runs
with `--locked`, so `bpf/Cargo.lock` is checked in.

## License

GPL-2.0-only, see [LICENSE](LICENSE). The BPF side has to be GPL for the
kernel to load it, and scx_rustsched is GPL-2.0-only.
