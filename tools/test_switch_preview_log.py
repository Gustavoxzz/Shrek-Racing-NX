#!/usr/bin/env python3
"""Test the Switch preview's actual bounded log callback on a POSIX host."""
import argparse
import pathlib
import subprocess
import tempfile

p = argparse.ArgumentParser()
p.add_argument('source', type=pathlib.Path, help='patched switch_main.c')
a = p.parse_args()
s = a.source.read_text(encoding='utf-8')
body = s[s.index('#define DIAG_LOG_LIMIT'):s.index('static int diag_open')]
pre = '''#include <stdio.h>
#include <stdlib.h>
#include <string.h>
typedef int Mutex;
static void mutexLock(Mutex *m) {(void)m;}
static void mutexUnlock(Mutex *m) {(void)m;}
'''
test = '''
int main(void) {
    diag_sink=tmpfile(); if (!diag_sink) return 1;
    char data[4093]; memset(data,'X',sizeof data);
    for (int i=0; i<600; i++) if (diag_write(NULL,data,sizeof data)!=(int)sizeof data) return 2;
    if (diag_bytes!=DIAG_LOG_LIMIT || ftell(diag_sink)!=(long)DIAG_LOG_LIMIT) return 3;
    if (fseek(diag_sink,-100,SEEK_END)) return 4;
    char tail[101]={0}; if (fread(tail,1,100,diag_sink)!=100) return 5;
    if (!strstr(tail,"log cap reached")) return 6;
    fclose(diag_sink); puts("PASS: bounded log, truncation marker and flush"); return 0;
}
'''
with tempfile.TemporaryDirectory(prefix='shrek-preview-test-') as d:
    src = pathlib.Path(d) / 'test.c'
    exe = pathlib.Path(d) / 'test'
    src.write_text(pre + body + test, encoding='utf-8')
    subprocess.run(['cc','-Wall','-Wextra','-Werror',str(src),'-o',str(exe)], check=True)
    subprocess.run([str(exe)], check=True)
