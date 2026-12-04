// This software may be used and distributed according to the terms of the
// GNU General Public License version 2.

//! `scx_truther`: loads the scheduler in bpf/ and tells the truth until Ctrl-C.

use scx_truther::scheduler::Opts;

scx_rustsched_loader::main!(
    "A useless sched_ext scheduler written in Rust BPF that tells the truth",
    Opts
);
