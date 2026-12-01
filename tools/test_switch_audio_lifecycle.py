#!/usr/bin/env python3
"""Exercise the actual Switch audio lifecycle with pthread/libnx mocks on a host."""
import argparse, ast
from pathlib import Path
import subprocess, tempfile
p=argparse.ArgumentParser();p.add_argument('source',type=Path);a=p.parse_args()
other=ast.parse((Path(__file__).parent/'test_switch_ge_lifecycle.py').read_text(encoding='utf-8-sig'))
headers=next(ast.literal_eval(n.value) for n in other.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='headers' for t in n.targets))
extra=r'''
typedef uint32_t u32;
typedef struct AudioOutBuffer { struct AudioOutBuffer *next; void *buffer; uint64_t buffer_size,data_size,data_offset; } AudioOutBuffer;
extern int mock_stop, mock_exit;
static inline Result audoutInitialize(void){return 0;} static inline Result audoutStartAudioOut(void){return 0;}
static inline Result audoutStopAudioOut(void){mock_stop++;return 0;} static inline void audoutExit(void){mock_exit++;}
static inline Result audoutAppendAudioOutBuffer(AudioOutBuffer *b){(void)b;return 0;}
static inline Result audoutWaitPlayFinish(AudioOutBuffer **b,u32 *n,uint64_t ns){(void)b;(void)n;(void)ns;svcSleepThread(1000000);return 1;}
static inline void armDCacheFlush(void *p,size_t n){(void)p;(void)n;}
'''
headers=headers.replace('#endif',extra+'\n#endif')
test=r'''
#include <stdint.h>
#include <stdio.h>
__thread int is_worker; int closed_threads, mock_stop, mock_exit;
int sr_audio_init(void);void sr_audio_shutdown_switch(void);void sr_audio_push(int,const int16_t*,int,int,int);int sr_audio_queued(int);int sr_audio_is_active(void);
int main(void){int16_t frames[8]={0}; for(int i=0;i<2;i++) {if(sr_audio_init()||!sr_audio_is_active())return 1;sr_audio_push(0,frames,4,32767,32767);if(sr_audio_queued(0)!=4)return 2;sr_audio_shutdown_switch();if(sr_audio_is_active()||closed_threads!=i+1||mock_stop!=i+1||mock_exit!=i+1)return 3;sr_audio_shutdown_switch();if(closed_threads!=i+1)return 4;}puts("PASS: audio queue and two cooperative init/shutdown cycles");return 0;}
'''
with tempfile.TemporaryDirectory(prefix='shrek-audio-test-') as tmp:
 d=Path(tmp);(d/'switch.h').write_text(headers);(d/'test.c').write_text(test)
 subprocess.run(['cc','-std=gnu11','-pthread','-O2','-I'+str(d),str(a.source),str(d/'test.c'),'-lm','-o',str(d/'test')],check=True)
 subprocess.run([str(d/'test')],timeout=15,check=True)
