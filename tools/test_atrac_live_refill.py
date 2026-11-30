#!/usr/bin/env python3
"""Exercise the actual ATRAC window implementation with synthetic guest memory."""
import argparse
import pathlib
import subprocess
import tempfile

P = argparse.ArgumentParser()
P.add_argument('source', type=pathlib.Path, help='hle_audio_codec.c to exercise')
P.add_argument('--sanitize', action='store_true', help='enable address and undefined-behavior sanitizers')
args = P.parse_args()
source = args.source.read_text(encoding='utf-8')
start = source.index('void atrac_stream_window_free(Atrac *a) {')
end = source.index('#define ATRAC_ERROR_BAD_CODEC_PARAMS', start)
window = source[start:end]
harness = r'''
#include <assert.h>
#include <stddef.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
typedef struct { uint32_t buf, bufferMaxSize, bufferPos, bufferValidBytes;
 uint8_t *streamWindow; uint32_t streamWindowSize,streamWindowRead,streamWindowWrite,streamWindowQueued; } Atrac;
static uint8_t mem[512];
static int atrac_streamed_state(const Atrac *a) { (void)a; return 1; }
static uint8_t checked_read(uint32_t p) { assert(p < sizeof(mem)); return mem[p]; }
#define MEM_R8(p) checked_read(p)
WINDOW
int main(void) {
 Atrac a={0}, b={0}; uint8_t out[32];
 a.buf=100; a.bufferMaxSize=16; a.bufferPos=12; a.bufferValidBytes=4;
 b.buf=200; b.bufferMaxSize=16; b.bufferPos=0; b.bufferValidBytes=0;
 for (int i=0;i<16;i++){mem[100+i]=(uint8_t)(i+1);mem[200+i]=(uint8_t)(80+i);}
 assert(atrac_stream_window_init(&a)); assert(atrac_stream_window_init(&b));
 assert(atrac_stream_window_append(&a,0,8));
 assert(atrac_stream_window_append(&b,0,4));
 /* A producer completes the refill after it has been announced. */
 for(int i=0;i<4;i++) mem[100+i]=(uint8_t)(40+i);
 /* Simulate an interleaved partial producer write before the second half. */
 assert(atrac_stream_window_peek(&a,out,12));
 for(int i=0;i<4;i++) assert(out[i]==(uint8_t)(13+i));
 for(int i=0;i<4;i++) assert(out[i+4]==(uint8_t)(40+i));
 for(int i=4;i<8;i++) assert(out[i+4]==(uint8_t)(i+1));
 for(int i=4;i<8;i++) mem[100+i]=(uint8_t)(40+i);
 assert(atrac_stream_window_peek(&a,out,12));
 for(int i=0;i<8;i++) assert(out[i+4]==(uint8_t)(40+i));
 /* A separate queued context observes a later overwrite without affecting a. */
 mem[200]=99;
 assert(atrac_stream_window_peek(&b,out,4)); assert(out[0]==99);
 for(int i=1;i<4;i++) assert(out[i]==(uint8_t)(80+i));
 atrac_stream_window_consume(&a,6); assert(a.streamWindowQueued==6);
 assert(atrac_stream_window_append(&a,8,6));
 assert(atrac_stream_window_peek(&a,out,12));
 for(int i=0;i<6;i++) assert(out[i]==(uint8_t)(42+i));
 for(int i=0;i<6;i++) assert(out[i+6]==(uint8_t)(9+i));
 assert(!atrac_stream_window_append(&a,0,5)); assert(a.streamWindowQueued==12);
 atrac_stream_window_consume(&a,12); assert(a.streamWindowQueued==0);
 assert(!atrac_stream_window_peek(&a,out,1));
 assert(atrac_stream_window_append(&a,14,4));
 mem[114]=91;mem[115]=92;mem[100]=93;mem[101]=94;
 assert(atrac_stream_window_peek(&a,out,4)); assert(out[0]==91 && out[1]==92 && out[2]==93 && out[3]==94);
 /* Reconfiguring a context discards old queued entries and retains b. */
 a.bufferPos=4; a.bufferValidBytes=3; assert(atrac_stream_window_init(&a));
 assert(a.streamWindowQueued==3 && atrac_stream_window_peek(&a,out,3));
 assert(out[0]==44 && out[1]==45 && out[2]==46);
 assert(atrac_stream_window_peek(&b,out,4) && out[0]==99);
 atrac_stream_window_free(&a); atrac_stream_window_free(&b);
 assert(!a.streamWindow && !b.streamWindow); return 0;
}
'''.replace('WINDOW', window)
with tempfile.TemporaryDirectory() as tmp:
    c = pathlib.Path(tmp)/'window.c'; exe = pathlib.Path(tmp)/'window'
    c.write_text(harness, encoding='utf-8')
    flags = ['-fsanitize=address,undefined', '-fno-omit-frame-pointer'] if args.sanitize else []
    subprocess.run(['cc','-std=c11','-O0','-g','-Wall','-Wextra',*flags,str(c),'-o',str(exe)],check=True)
    subprocess.run([str(exe)],check=True)
print('PASS: late and partial refill, overwrite, wrap, capacity, reconfiguration and independent contexts')
