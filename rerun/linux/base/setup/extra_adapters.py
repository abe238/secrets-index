# exec'd by gen_adapters.py: rbw, Bitwarden CLI, fnox-lite.
rbv = ver([T + "rbw", "--version"])
vwv = ver([T + "vaultwarden", "--version"])
rb_env = {"HOME": f"{ST}/rbw/home"}
rbnote = (f"rbw against Vaultwarden {vwv} in the same container (SQLite, HTTPS on 127.0.0.1:8222 with a throwaway local CA), dummy account, PBKDF2 600000. rbw-agent running and unlocked: "
          "it holds the vault keys in memory and reads the locally synced, still-encrypted copy; no server round trip per get. One login item per secret.")
if os.path.isdir(f"{ST}/rbw/home"):
    add("rbw-get1", "rbw", rbv, "daemon", "get1", [T + "rbw", "get", N1], rbnote, rb_env)
    add("rbw-get1big", "rbw", rbv, "daemon", "get1big", [T + "rbw", "get", BIG], rbnote, rb_env)
    add("rbw-get5", "rbw", rbv, "daemon", "get5", loop5(T + "rbw", "get"), rbnote + LOOP_NOTE, rb_env)
if os.path.exists(f"{ST}/bw/session") and os.path.getsize(f"{ST}/bw/session") > 10:
    bwv = ver([T + "bw", "--version"], env={"HOME": f"{ST}/bw/home", "BITWARDENCLI_APPDATA_DIR": f"{ST}/bw/data", "NODE_EXTRA_CA_CERTS": "/opt/fasb/tls/ca.pem"})
    bw_env = {"HOME": f"{ST}/bw/home", "BITWARDENCLI_APPDATA_DIR": f"{ST}/bw/data", "NODE_EXTRA_CA_CERTS": "/opt/fasb/tls/ca.pem", "BW_SESSION": open(f"{ST}/bw/session").read().strip()}
    add("bw-get1", "bw (Bitwarden CLI)", bwv, "soft", "get1", [T + "bw", "get", "password", N1],
        f"EXTRA: official Bitwarden CLI (OSS build) against the same local Vaultwarden {vwv}, already logged in and unlocked, BW_SESSION in the environment "
        "(a dummy session key). No daemon: every call loads and decrypts the local vault copy.", bw_env)
if os.path.exists(T + "fnox-lite"):
    flv = ver([T + "fnox-lite", "--version"])
    e = {"FNOX_AGE_KEY_FILE": KEY, "FNOX_DAEMON": "off"}
    n = "EXTRA: fnox-lite release build (fewer providers compiled in), age provider, daemon off, same fnox.toml as the fnox-age rows."
    add("fnox-lite-age-get1", "fnox-lite", flv, "soft", "get1", [T + "fnox-lite", "get", N1], n, e, f"{ST}/fnox")
    add("fnox-lite-age-run1", "fnox-lite", flv, "soft", "run1", [T + "fnox-lite", "exec", "--", PRINTENV, N1], n + " fnox exec (injects all 51).", e, f"{ST}/fnox")
