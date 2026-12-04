%global _default_patch_fuzz 2
%global commitdate 20261204
%global commit 79d28fd95e250e2ddf08fdada0fb6540e8c463a4
%global revision 1
%global shortcommit %(c=%{commit}; echo ${c:0:7})

%define _disable_source_fetch 0
# Available profiles: "release", "release-tiny", "release-fast", "release-dist"
# See: https://github.com/sirlucjan/scx_truther/blob/master/Cargo.toml
%global mode release-dist

Name:           scx-truther-git
Version:        0.7.0.%{commitdate}.%{revision}.git.%{shortcommit}
Release:        1%{?dist}
Summary:        Useless sched_ext scheduler that tells the truth

License:        GPL-2.0-only
URL:            https://github.com/sirlucjan/scx_truther
Source0:        %{URL}/archive/%{commit}/scx_truther-%{commit}.tar.gz

BuildRequires:  gcc
BuildRequires:  make
BuildRequires:  git
# The package's rust-version (MSRV).
BuildRequires:  cargo >= 1.91
BuildRequires:  rust >= 1.91
BuildRequires:  rust-src
# bindgen, for the scx crates the loader is built on.
BuildRequires:  clang >= 21
# llvm-objcopy and llvm-nm, for the BPF objects.
BuildRequires:  llvm >= 21
BuildRequires:  elfutils-libelf
BuildRequires:  elfutils-libelf-devel
BuildRequires:  zlib
# Not in Fedora; built in this COPR project (needed for Rust BPF schedulers)
BuildRequires:  bpf-linker
Requires:  elfutils-libelf
# Exactly one scx-truther variant can be installed.
Conflicts: scx-truther
Provides: scx-truther = %{version}-%{release}

%description
scx_truther is a useless sched_ext scheduler built on scx_rustsched: its BPF side, written in Rust, puts every task in one global FIFO, and its user space side dispenses astrology, conspiracy theories, numerology and cryptid sightings. It exists as a demonstration and a teaching tool, not for performance. Running it needs Linux 7.2 or newer, or a kernel with the sched_ext cid interface backported.

%prep
%autosetup -p1 -n scx_truther-%{commit}

%build
export CARGO_HOME=%{_builddir}/.cargo
# The Rust BPF scheduler: bpfel-unknown-none has no linker in its target
# spec, so rustc may fall back to its default linker. Force bpf-linker;
# scx_rustsched_build's inner cargo inherits these.
export CARGO_TARGET_BPFEL_UNKNOWN_NONE_LINKER=bpf-linker
export CARGO_TARGET_BPFEB_UNKNOWN_NONE_LINKER=bpf-linker
cargo fetch --locked
# build.rs builds bpf/ with a cargo of its own, for the BPF target and with
# build-std, which --frozen does not reach. Fetch what that needs as well,
# the dependencies of the standard library's workspace included.
RUSTC_BOOTSTRAP=1 cargo fetch --locked --manifest-path bpf/Cargo.toml \
     --target bpfel-unknown-none -Z build-std=core

# Toolchain versions, for the build log.
rustc -vV
bpf-linker --version

cargo build \
     --profile=%{mode} \
     --frozen

%check
export CARGO_HOME=%{_builddir}/.cargo
export CARGO_TARGET_BPFEL_UNKNOWN_NONE_LINKER=bpf-linker
export CARGO_TARGET_BPFEB_UNKNOWN_NONE_LINKER=bpf-linker
# The profile of the build: the dev profile would build every dependency
# and the BPF objects a second time.
cargo test \
     --profile=%{mode} \
     --frozen

%install
install -Dm755 target/%{mode}/scx_truther %{buildroot}%{_bindir}/scx_truther

%files
%license LICENSE
%doc README.md
%{_bindir}/scx_truther
