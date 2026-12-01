#!/usr/bin/env python3
"""Host lifecycle regression for the actual Switch GE queue with pthread mocks."""
import argparse
from pathlib import Path
import subprocess
import tempfile
p=argparse.ArgumentParser();p.add_argument('source',type=Path);a=p.parse_args()
headers=r'''
#ifndef MOCK_SWITCH_H
#define MOCK_SWITCH_H
#include <stdint.h>
#include <pthread.h>
#include <time.h>
#include <unistd.h>
typedef int Result; typedef uint32_t Handle; typedef pthread_mutex_t Mutex; typedef pthread_cond_t CondVar;
typedef struct { pthread_t t; Handle handle; void (*fn)(void *); void *arg; } Thread;
#define R_FAILED(r) ((r)!=0)
extern __thread int is_worker; extern int closed_threads;
static inline void mutexInit(Mutex *m){pthread_mutex_init(m,0);} static inline void mutexLock(Mutex *m){pthread_mutex_lock(m);} static inline void mutexUnlock(Mutex *m){pthread_mutex_unlock(m);}
static inline void condvarInit(CondVar *c){pthread_cond_init(c,0);} static inline void condvarWait(CondVar *c,Mutex *m){pthread_cond_wait(c,m);} static inline void condvarWakeOne(CondVar *c){pthread_cond_signal(c);}
static inline void *trampoline(void *p){Thread *t=p;is_worker=1;t->fn(t->arg);return 0;}
static inline Result threadCreate(Thread *t,void (*fn)(void *),void *arg,void *stack,size_t size,int priority,int core){(void)stack;(void)size;(void)priority;(void)core;t->fn=fn;t->arg=arg;t->handle=42;return 0;}
static inline Result threadStart(Thread *t){return pthread_create(&t->t,0,trampoline,t);} static inline Result threadWaitForExit(Thread *t){return pthread_join(t->t,0);} static inline void threadClose(Thread *t){(void)t;closed_threads++;}
static inline Handle threadGetCurHandle(void){return is_worker?42:1;} static inline void svcSleepThread(uint64_t ns){struct timespec t={0,(long)ns};nanosleep(&t,0);}
#endif
'''
sdl=r'''#include <stdint.h>
#include <time.h>
static inline uint64_t SDL_GetTicksNS(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return (uint64_t)t.tv_sec*1000000000ull+t.tv_nsec;}
'''
test=r'''
#include <stdint.h>
#include <stdio.h>
#include "ge_async.h"
__thread int is_worker; int closed_threads; uint64_t nk_switch_ge_ns; uint32_t g_ge_stall_addr;
uint32_t ge_run_list(uint32_t pc,int resume){(void)pc;(void)resume;return 0;}
uint32_t ge_last_finish_id(void){return 123;}
void sr_gpu_vram_dirty_now(uint32_t addr,uint32_t size){(void)addr;(void)size;}
void ge_async_worker_present(uint32_t addr,int fmt,uint32_t stride){(void)addr;(void)fmt;(void)stride;}
int main(void){
 for(int round=0;round<10;round++){
  if(!ge_async_start() || !ge_async_active())return 1;
  for(int i=0;i<20;i++){ge_async_list_begin(i,0x1000u+4u*i);ge_async_run(i,0,0);}
  ge_async_join(); int slot;uint32_t id; int n=0;
  while(ge_async_pop_result(&slot,&id)){if(slot!=n || id!=123)return 2;n++;}
  if(n!=20)return 3;ge_async_stop(); if(ge_async_active() || closed_threads!=round+1)return 4;
  ge_async_stop();if(closed_threads!=round+1)return 5;
 }
 puts("PASS: 10 worker start/drain/stop cycles; queued list results preserved");return 0;
}
'''
with tempfile.TemporaryDirectory(prefix='shrek-ge-test-') as tmp:
 d=Path(tmp);(d/'SDL3').mkdir();(d/'switch.h').write_text(headers);(d/'SDL3/nk_switch_sdl.h').write_text(sdl);(d/'test.c').write_text(test)
 subprocess.run(['cc','-std=gnu11','-pthread','-O2','-I'+str(d),'-I'+str(a.source.parent),str(a.source),str(d/'test.c'),'-o',str(d/'test')],check=True)
 subprocess.run([str(d/'test')],timeout=15,check=True)
