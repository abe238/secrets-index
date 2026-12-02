//! sb-child: the shared child program for run1, run1-masked and run5.
//!
//! usage: sb-child NONCE [--raw] NAME...
//!
//! stdout, one write:
//!   SBCHILD names N1,N2,...          sorted names of inherited variables starting with BENCH_ ("-" if none)
//!   SBCHILD digest NAME HEX          sha256(value bytes || NONCE bytes) per requested NAME, or "absent"
//!   SBCHILD raw NAME SBRAW[value]SBRAW     only with --raw (masked cases), once per requested NAME
//! stderr, one write: the same "SBCHILD raw" lines (only with --raw), so masking of both streams is tested.
//! Exit 0, or 2 on a usage error. It never reads files and never touches the network.

use sbnative::{hex, sha256};
use std::ffi::OsString;
use std::io::Write;
use std::os::unix::ffi::{OsStrExt, OsStringExt};

fn main() {
    let mut args = std::env::args_os().skip(1);
    let nonce: Vec<u8> = match args.next() {
        Some(n) => n.into_vec(),
        None => {
            let _ = std::io::stderr().write_all(b"usage: sb-child NONCE [--raw] NAME...\n");
            std::process::exit(2);
        }
    };
    let mut raw = false;
    let mut names: Vec<OsString> = Vec::new();
    for a in args {
        if a.as_bytes() == b"--raw" {
            raw = true;
        } else {
            names.push(a);
        }
    }
    let mut inherited: Vec<Vec<u8>> = std::env::vars_os()
        .map(|(k, _)| k.into_vec())
        .filter(|k| k.starts_with(b"BENCH_"))
        .collect();
    inherited.sort();
    let mut out: Vec<u8> = Vec::with_capacity(256);
    out.extend_from_slice(b"SBCHILD names ");
    if inherited.is_empty() {
        out.push(b'-');
    } else {
        out.extend_from_slice(&inherited.join(&b","[..]));
    }
    out.push(b'\n');
    let mut rawlines: Vec<u8> = Vec::new();
    for n in &names {
        out.extend_from_slice(b"SBCHILD digest ");
        out.extend_from_slice(n.as_bytes());
        out.push(b' ');
        match std::env::var_os(n) {
            Some(v) => {
                let mut buf = v.as_bytes().to_vec();
                buf.extend_from_slice(&nonce);
                out.extend_from_slice(hex(&sha256(&buf)).as_bytes());
                if raw {
                    rawlines.extend_from_slice(b"SBCHILD raw ");
                    rawlines.extend_from_slice(n.as_bytes());
                    rawlines.extend_from_slice(b" SBRAW[");
                    rawlines.extend_from_slice(v.as_bytes());
                    rawlines.extend_from_slice(b"]SBRAW\n");
                }
            }
            None => out.extend_from_slice(b"absent"),
        }
        out.push(b'\n');
    }
    out.extend_from_slice(&rawlines);
    let _ = std::io::stdout().write_all(&out);
    if raw {
        let _ = std::io::stderr().write_all(&rawlines);
    }
}
