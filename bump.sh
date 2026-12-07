NEW=$(git ls-remote https://github.com/sched-ext/scx refs/heads/main | cut -f1)
sed -i "s/rev = \"[0-9a-f]\{40\}\"/rev = \"$NEW\"/" Cargo.toml bpf/Cargo.toml
cargo update
(cd bpf && cargo update)
cargo build --release
