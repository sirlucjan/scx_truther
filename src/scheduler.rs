// This software may be used and distributed according to the terms of the
// GNU General Public License version 2.

use std::sync::mpsc::{self, RecvTimeoutError, Sender};
use std::sync::{Mutex, PoisonError};
use std::thread::JoinHandle;
use std::time::Duration;

use log::{info, warn};
use scx_rustsched_loader::{Attached, Scheduler};

use crate::truth::{Mode, Oracle};
use crate::util::seed_from_system;

/// How often the scheduler shares a new piece of wisdom on top of, you
/// know, the FIFO. 13 seconds because it felt right.
const READING_INTERVAL: Duration = Duration::from_secs(13);

const BANNER: &str = r#"
        .-"""-.
       /  ⁺  ⁺  \
      |  ✦  ⁺  ✦  |
       \  ⁺  ⁺  /
        `-.....-'
         scx_truther
"#;

/// The thread giving the periodic readings: it stops once `stop` is dropped.
type Reader = (Sender<()>, JoinHandle<()>);

/// The scheduler's options. None of them is a tunable of the BPF side,
/// which has nothing to tune.
#[derive(clap::Args)]
pub struct Opts {
    /// Which flavor of nonsense the periodic readings stick to: all,
    /// astrology, conspiracy, numerology, mercury, cryptid, tarot, runes,
    /// eightball (or 8ball), omen, biorhythm.
    #[clap(long, default_value = "all", value_parser = parse_mode)]
    mode: Mode,

    #[clap(skip)]
    reader: Mutex<Option<Reader>>,
}

fn parse_mode(arg: &str) -> Result<Mode, String> {
    Mode::parse(arg).ok_or_else(|| format!("the oracle knows no mode called {arg:?}"))
}

impl Scheduler for Opts {
    /// The BPF scheduler is attached: say so, give the full reading, and
    /// leave a thread behind for the periodic ones.
    fn attached(&self, attached: &Attached<'_>) {
        for line in BANNER.lines() {
            info!("{line}");
        }

        warn!("scx_truther is NOT a serious scheduler");
        warn!("This scheduler does NOT optimize anything: every task waits in one global FIFO");
        warn!("This scheduler exists only as a demo, a joke, and a cry for help");
        info!(
            "{} {} attached on {}",
            attached.name(),
            attached.version(),
            attached.kernel_release()
        );
        info!("Mode: {}", self.mode.name());

        let mut oracle = Oracle::new(seed_from_system(), self.mode);

        info!("The truth for this system:");
        oracle.full_reading();

        let (stop, stopped) = mpsc::channel();
        let thread = std::thread::spawn(move || {
            while let Err(RecvTimeoutError::Timeout) = stopped.recv_timeout(READING_INTERVAL) {
                oracle.one_truth();
            }
        });
        *self.reader.lock().unwrap_or_else(PoisonError::into_inner) = Some((stop, thread));
    }

    /// The scheduler was unregistered without an error: no reading may
    /// come after the final truth.
    fn stopped(&self, name: &str, why: &str) {
        self.silence();

        info!("{name} stopped: {why}");
        info!("Final truth: you ran a joke scheduler on purpose. No judgment.");
    }
}

impl Opts {
    /// Stop the periodic readings and wait for the thread giving them. The
    /// lock is released before the join.
    fn silence(&self) {
        let reader = self
            .reader
            .lock()
            .unwrap_or_else(PoisonError::into_inner)
            .take();
        if let Some((stop, thread)) = reader {
            drop(stop);
            if thread.join().is_err() {
                warn!("The oracle did not go quietly");
            }
        }
    }
}

/// The loader calls `stopped()` only on a clean exit. When the kernel ejects
/// the scheduler, or the run fails after the attach, the readings stop here.
impl Drop for Opts {
    fn drop(&mut self) {
        self.silence();
    }
}
