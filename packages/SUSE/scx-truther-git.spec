%define _disable_source_fetch 0
%define _lto_cflags %{nil}
%define llvm_min_ver 21
%global _default_patch_fuzz 2
%global commitdate 20261204
%global commit 79d28fd95e250e2ddf08fdada0fb6540e8c463a4
%global revision 1
%global shortcommit %(c=%{commit}; echo ${c:0:7})
# Available profiles: "release", "release-tiny", "release-fast", "release-dist"
# See: https://github.com/sirlucjan/scx_truther/blob/master/Cargo.toml
%global mode release-dist

Name:           scx-truther-git
Version:        0.7.0.%{commitdate}.%{revision}.git.%{shortcommit}
Release:        1
Summary:        Useless sched_ext scheduler that tells the truth
License:        GPL-2.0-only
URL:            https://github.com/sirlucjan/scx_truther
Source0:        %{URL}/archive/%{commit}/scx_truther-%{commit}.tar.gz

# Not in openSUSE; built in this COPR project (needed for Rust BPF schedulers)
BuildRequires:  bpf-linker
# bindgen, for the scx crates the loader is built on.
BuildRequires:  clang >= %{llvm_min_ver}
BuildRequires:  gcc
# libbpf is the vendored one of libbpf-sys: it needs these two and make.
BuildRequires:  libelf-devel
BuildRequires:  zlib-devel
BuildRequires:  make
# llvm-objcopy and llvm-nm, for the BPF objects.
BuildRequires:  llvm >= %{llvm_min_ver}
BuildRequires:  pkgconfig
# The package's rust-version (MSRV).
BuildRequires:  rust+cargo >= 1.91
BuildRequires:  rust-src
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
# spec, so openSUSE's rustc falls back to its default linker (clang). Force
# bpf-linker; scx_rustsched_build's inner cargo inherits these.
export CARGO_TARGET_BPFEL_UNKNOWN_NONE_LINKER=bpf-linker
export CARGO_TARGET_BPFEB_UNKNOWN_NONE_LINKER=bpf-linker
cargo fetch --locked
# build.rs builds bpf/ with a cargo of its own, for the BPF target and with
# build-std, which --frozen does not reach. Fetch what that needs as well,
# the dependencies of the standard library's workspace included.
RUSTC_BOOTSTRAP=1 cargo fetch --locked --manifest-path bpf/Cargo.toml \
     --target bpfel-unknown-none -Z build-std=core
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
