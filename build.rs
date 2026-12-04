// This software may be used and distributed according to the terms of the
// GNU General Public License version 2.
//
// Builds the Rust BPF scheduler in bpf/ and leaves its objects in OUT_DIR,
// where src/main.rs picks them up. On a host without the Rust BPF toolchain
// (rust-src, bpf-linker, llvm-objcopy, llvm-nm) the build only warns, and
// the binary refuses to start.

fn main() {
    scx_rustsched_build::build_default();
}
