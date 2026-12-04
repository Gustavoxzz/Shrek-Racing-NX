#!/usr/bin/env python3
"""Exercise the actual Switch ctrl logging block using synthetic guest samples."""
import argparse
from pathlib import Path
import subprocess
import tempfile

def main():
    p = argparse.ArgumentParser()
    p.add_argument("checkout", type=Path)
    args = p.parse_args()
    src = (args.checkout / "src/rt/hle_input.c").read_text()
    start = src.index("    {\n        static uint32_t last_btn", src.index("static uint32_t ctrl_fill_n"))
    end = src.index("\n#endif", start)
    block = src[start:end]
    harness = r'''
    #include <stdint.h>
    #include <stdio.h>
    #include <limits.h>
    #define CTRL_RING 64
    typedef struct { uint32_t btn; uint8_t lx, ly; } CtrlSample;
    static CtrlSample s_ctrl_ring[CTRL_RING];
    static int s_ctrl_w = 1;
    static unsigned s_ctrl_sampling_mode = 1, s_ctrl_sampling_cycle = 0;
    static int logs;
    #define fprintf(...) (++logs)
    static void sample(int x, int y, unsigned buttons) {
        int peek=1, negate=0, avail=1; uint32_t buf=0x8804000;
        s_ctrl_ring[0]=(CtrlSample){buttons,x,y};
        BLOCK
    }
    int main(void) {
        sample(128,128,0); if(logs!=1) return 1;
        sample(140,128,0); if(logs!=1) return 2;
        sample(152,128,0); if(logs!=2) return 3;
        sample(152,152,0); if(logs!=3) return 4;
        sample(152,152,1); if(logs!=4) return 5;
        sample(128,128,1); if(logs!=5) return 6;
        return 0;
    }
    '''.replace("BLOCK", block)
    with tempfile.TemporaryDirectory() as d:
        c = Path(d) / "test.c"
        c.write_text(harness)
        subprocess.run(["cc", "-std=c11", "-O2", str(c), "-o", str(Path(d)/"test")], check=True)
        subprocess.run([str(Path(d)/"test")], check=True)
    print("control logging: synthetic axis and button transitions passed")

if __name__ == "__main__":
    main()
