#!/usr/bin/env python3
"""Test the emergency debug callback with ordinary host file descriptors."""
import argparse
from pathlib import Path
import subprocess
import tempfile

def main():
    p = argparse.ArgumentParser()
    p.add_argument("checkout", type=Path)
    args = p.parse_args()
    src = (args.checkout / "src/rt/switch/ge_dk.c").read_text()
    start = src.index("static int s_deko_error_fd")
    end = src.index("static void phase11_submit", start)
    callback = src[start:end]
    harness = r'''
    #include <stdio.h>
    #include <stdint.h>
    #include <stdatomic.h>
    #include <unistd.h>
    #include <fcntl.h>
    typedef enum { DkResult_Success, DkResult_Fail } DkResult;
    CALLBACK
    int main(int argc, char **argv) {
        if (argc != 2) return 1;
        s_deko_error_fd = open(argv[1], O_RDWR|O_CREAT|O_TRUNC, 0600);
        if (s_deko_error_fd < 0) return 2;
        atomic_store(&s_diag_frame, 32);
        phase11_deko_error(0, "first", DkResult_Success, "ignored");
        phase11_deko_error(0, "flush", DkResult_Fail, "queue error");
        phase11_deko_error(0, "second", DkResult_Fail, "ignored");
        return close(s_deko_error_fd) != 0;
    }
    '''.replace("CALLBACK", callback)
    with tempfile.TemporaryDirectory() as d:
        c, binary, log = (Path(d)/n for n in ("test.c", "test", "log"))
        c.write_text(harness)
        subprocess.run(["cc", "-std=c11", "-O2", str(c), "-o", str(binary)], check=True)
        subprocess.run([str(binary), str(log)], check=True)
        data = log.read_text()
        assert "context=flush result=1 message=queue error frames=32" in data, data
        assert data.count("DEKO_FATAL") == 1 and "ignored" not in data, data
    print("deko callback: isolated descriptor and one fatal record passed")

if __name__ == "__main__":
    main()
