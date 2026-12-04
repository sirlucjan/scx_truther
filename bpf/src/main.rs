// This software may be used and distributed according to the terms of the
// GNU General Public License version 2.

//! `scx_truther`: the part that runs in the kernel.
//!
//! A global FIFO, and nothing else: a waking task prefers an idle CPU of its
//! LLC if there is one, and every task that has to wait goes to the back of
//! the kernel's global queue with the default slice. No vtime, no
//! priorities, no state per task. The truth is told from user space, see
//! ../../src/scheduler.rs.

#![no_std]
#![no_main]

use scx::prelude::*;
use scx_rustsched as scx;

#[scx::scheduler(name = "truther")]
impl Truther {
    fn select_cid(task: &Task, prev: Cid, _flags: WakeFlags) -> Cid {
        idle::pick(task, prev, Scope::Llc, Kind::AnyCpu).unwrap_or(prev)
    }

    fn enqueue(task: &Task, flags: EnqFlags) {
        dsq::insert(task, Dsq::Global, SLICE_DFL, flags);
    }
}
